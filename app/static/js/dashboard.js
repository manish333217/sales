/* Dashboard overview and custom dashboard builder actions. */

document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("monthlyRevenueChart")) {
        loadDashboardData();
        document.getElementById("refreshDashboardButton")?.addEventListener("click", refreshDashboard);
    }
    if (document.getElementById("dashboardForm")) initializeCustomDashboard();
});

async function loadDashboardData() {
    const status = document.getElementById("dashboardStatus");
    try {
        const [summary, daily, monthly, products, categories] = await Promise.all([
            apiGet("/api/revenue/summary"),
            apiGet("/api/analytics/trends"),
            apiGet("/api/revenue/monthly"),
            apiGet("/api/analytics/top-products?limit=10"),
            apiGet("/api/analytics/top-categories?limit=10")
        ]);
        setText("totalRevenue", formatCurrency(summary.total_revenue));
        setText("totalOrders", formatNumber(summary.total_orders));
        setText("averageOrderValue", formatCurrency(summary.average_order_value));

        let growth = "--";
        if (monthly.length >= 2) {
            const latest = Number(monthly[monthly.length - 1].revenue || 0);
            const previous = Number(monthly[monthly.length - 2].revenue || 0);
            if (previous > 0) {
                const delta = ((latest - previous) / previous) * 100;
                growth = `${delta >= 0 ? "+" : ""}${delta.toFixed(2)}%`;
            }
        }
        setText("salesGrowth", growth);
        setText("currentDate", new Date().toLocaleDateString("en-IN", { weekday: "short", day: "2-digit", month: "short", year: "numeric" }));
        const dailyData = daily.slice(-60);
        pageChart("salesTrendChart", "line", dailyData.map(x => x.date), [{ label: "Daily Revenue", data: dailyData.map(x => x.revenue), tension: .3 }]);
        pageChart("monthlyRevenueChart", "bar", monthly.map(x => `${x.year}-${String(x.month).padStart(2, "0")}`), [{ label: "Monthly Revenue", data: monthly.map(x => x.revenue) }]);
        pageChart("topProductsChart", "bar", products.map(x => x.product_name), [{ label: "Product Revenue", data: products.map(x => x.total_revenue) }]);
        pageChart("salesDistributionChart", "doughnut", categories.map(x => x.category), [{ data: categories.map(x => x.total_revenue) }]);
        if (status) { status.textContent = "Dashboard updated from current sales records."; status.style.display = "block"; }
    } catch (error) {
        console.error("Dashboard loading error:", error);
        if (status) { status.textContent = `Unable to load dashboard data: ${error.message}`; status.style.display = "block"; }
        throw error;
    }
}

async function refreshDashboard() {
    const button = document.getElementById("refreshDashboardButton");
    if (button) { button.disabled = true; button.dataset.originalText = button.textContent; button.textContent = "Refreshing..."; }
    try { await loadDashboardData(); }
    catch (error) { showError(error.message, "dashboardStatus"); }
    finally { if (button) { button.disabled = false; button.textContent = button.dataset.originalText || "Refresh Dashboard"; delete button.dataset.originalText; } }
}

/* ---------------- CUSTOM DASHBOARD BUILDER ---------------- */
function initializeCustomDashboard() {
    document.getElementById("previewDashboardButton")?.addEventListener("click", renderDashboardPreview);
    document.getElementById("refreshPreviewButton")?.addEventListener("click", renderDashboardPreview);
    document.getElementById("dashboardForm")?.addEventListener("submit", saveCustomDashboard);
    document.getElementById("loadDashboardsButton")?.addEventListener("click", loadCustomDashboards);
    document.getElementById("newDashboardButton")?.addEventListener("click", resetDashboardForm);
    document.getElementById("dashboardSearch")?.addEventListener("input", filterSavedDashboards);
    loadCustomDashboards().catch(error => showError(error.message, "dashboardStatus"));
    renderDashboardPreview();
}

function selectedDashboardWidgets() {
    return [...document.querySelectorAll(".widget-checkbox:checked")].map(el => el.value);
}

function renderDashboardPreview() {
    const container = document.getElementById("dashboardPreview");
    if (!container) return;
    const labels = {
        revenue: ["Revenue Summary", "bi-currency-rupee"],
        sales: ["Sales Overview", "bi-cart-check"],
        products: ["Top Products", "bi-box-seam"],
        performance: ["Team Performance", "bi-people"],
        forecast: ["Sales Forecast", "bi-graph-up"],
        categories: ["Category Analysis", "bi-pie-chart"],
        regional: ["Regional Sales", "bi-geo-alt"]
    };
    const widgets = selectedDashboardWidgets();
    container.innerHTML = "";
    if (!widgets.length) { container.textContent = "Select at least one widget to preview your dashboard."; return; }
    widgets.forEach(key => {
        const detail = labels[key]; if (!detail) return;
        const col = document.createElement("div"); col.className = "col-md-6";
        const card = document.createElement("div"); card.className = "preview-widget";
        const heading = document.createElement("h6");
        const icon = document.createElement("i"); icon.className = `bi ${detail[1]}`;
        heading.append(icon, document.createTextNode(` ${detail[0]}`));
        const desc = document.createElement("p"); desc.className = "mb-0"; desc.textContent = "This widget will use live database data on the dashboard.";
        card.append(heading, desc); col.append(card); container.append(col);
    });
}

async function saveCustomDashboard(event) {
    event.preventDefault();
    const form = document.getElementById("dashboardForm");
    const submit = form?.querySelector("button[type='submit']");
    const name = document.getElementById("dashboardName")?.value.trim();
    const widgets = selectedDashboardWidgets();
    if (!name) { showError("Dashboard name is required.", "dashboardStatus"); return; }
    if (!widgets.length) { showError("Select at least one dashboard widget.", "dashboardStatus"); return; }
    const payload = {
        name,
        user_key: "default",
        is_active: false,
        layout: {
            layout_type: document.getElementById("dashboardLayout")?.value || "2-column",
            description: document.getElementById("dashboardDescription")?.value.trim() || "",
            visibility: document.getElementById("dashboardVisibility")?.value || "private",
            refresh_interval: Number(document.getElementById("dashboardRefresh")?.value || 0),
            widgets
        }
    };
    if (submit) { submit.disabled = true; submit.dataset.originalText = submit.textContent; submit.textContent = "Saving..."; }
    try {
        const result = await apiPost("/api/custom-dashboards/", payload);
        showSuccess(`Dashboard "${result.name}" saved successfully.`, "dashboardStatus");
        await loadCustomDashboards();
        form.reset();
        renderDashboardPreview();
    } catch (error) {
        showError(error.message || "Unable to save dashboard.", "dashboardStatus");
    } finally {
        if (submit) { submit.disabled = false; submit.textContent = submit.dataset.originalText || "Save Dashboard"; delete submit.dataset.originalText; }
    }
}

async function loadCustomDashboards() {
    const container = document.getElementById("savedDashboardsList");
    if (!container) return;
    const dashboards = await apiGet("/api/custom-dashboards/?user_key=default");
    container.innerHTML = "";
    if (!dashboards.length) { container.textContent = "No saved dashboards found."; return; }
    dashboards.forEach(dashboard => {
        const card = document.createElement("div"); card.className = "saved-dashboard-item";
        card.dataset.searchText = `${dashboard.name || ""} ${dashboard.description || ""}`.toLowerCase();
        const title = document.createElement("h6"); title.textContent = dashboard.name || "Untitled Dashboard";
        const description = document.createElement("p"); description.textContent = dashboard.description || "";
        const state = document.createElement("small"); state.className = "d-block mb-2 text-muted"; state.textContent = dashboard.is_active ? "Active dashboard" : "Saved dashboard";
        const activate = document.createElement("button"); activate.type = "button"; activate.className = "btn btn-sm btn-primary me-2"; activate.textContent = dashboard.is_active ? "Active" : "Activate"; activate.disabled = Boolean(dashboard.is_active);
        activate.addEventListener("click", async () => { activate.disabled = true; try { await apiPost(`/api/custom-dashboards/${dashboard.id}/activate`, {}); showSuccess("Dashboard activated successfully.", "dashboardStatus"); await loadCustomDashboards(); } catch (e) { showError(e.message, "dashboardStatus"); activate.disabled = false; } });
        const remove = document.createElement("button"); remove.type = "button"; remove.className = "btn btn-sm btn-outline-danger"; remove.textContent = "Delete";
        remove.addEventListener("click", async () => { if (!confirmDelete(`Delete dashboard "${dashboard.name}"?`)) return; remove.disabled = true; try { await apiDelete(`/api/custom-dashboards/${dashboard.id}`); showSuccess("Dashboard deleted.", "dashboardStatus"); await loadCustomDashboards(); } catch (e) { showError(e.message, "dashboardStatus"); remove.disabled = false; } });
        card.append(title, description, state, activate, remove); container.append(card);
    });
    filterSavedDashboards();
}

function filterSavedDashboards() {
    const value = (document.getElementById("dashboardSearch")?.value || "").trim().toLowerCase();
    document.querySelectorAll(".saved-dashboard-item").forEach(card => {
        card.style.display = (card.dataset.searchText || card.textContent.toLowerCase()).includes(value) ? "" : "none";
    });
}

function resetDashboardForm() {
    const form = document.getElementById("dashboardForm");
    if (form) form.reset();
    renderDashboardPreview();
    hideMessage("dashboardStatus");
}
