/* Sales Analytics Dashboard - shared frontend utilities and page actions. */

const API_BASE_URL = window.location.origin;
const APP_CONFIG = { currency: "INR", locale: "en-IN" };
window.pageCharts = window.pageCharts || {};

async function apiRequest(endpoint, options = {}) {
    const requestOptions = { ...options, headers: { Accept: "application/json", ...(options.headers || {}) } };
    if (requestOptions.body && typeof requestOptions.body === "object" && !(requestOptions.body instanceof FormData)) {
        requestOptions.headers["Content-Type"] = "application/json";
        requestOptions.body = JSON.stringify(requestOptions.body);
    }
    const response = await fetch(`${API_BASE_URL}${endpoint}`, requestOptions);
    const contentType = response.headers.get("content-type") || "";
    const result = contentType.includes("application/json") ? await response.json() : await response.text();
    if (!response.ok) {
        const detail = typeof result === "object" ? (result.detail || result.message) : result;
        throw new Error(detail || `Request failed (${response.status})`);
    }
    return result;
}
const apiGet = endpoint => apiRequest(endpoint);
const apiPost = (endpoint, data) => apiRequest(endpoint, { method: "POST", body: data });
const apiPut = (endpoint, data) => apiRequest(endpoint, { method: "PUT", body: data });
const apiDelete = endpoint => apiRequest(endpoint, { method: "DELETE" });

function getElement(id) { return document.getElementById(id); }
function setText(id, value) { const el = getElement(id); if (el) el.textContent = value ?? ""; }
function setInputValue(id, value) { const el = getElement(id); if (el) el.value = value ?? ""; }
function formatCurrency(value) {
    return new Intl.NumberFormat(APP_CONFIG.locale, { style: "currency", currency: APP_CONFIG.currency, maximumFractionDigits: 2 }).format(Number(value || 0));
}
function formatNumber(value) { return new Intl.NumberFormat(APP_CONFIG.locale, { maximumFractionDigits: 2 }).format(Number(value || 0)); }
function formatPercentage(value) { return `${Number(value || 0).toFixed(2)}%`; }
function formatDate(value) {
    if (!value) return "-";
    const d = new Date(value);
    return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleDateString("en-IN");
}
function formatDateTime(value) {
    if (!value) return "-";
    const d = new Date(value);
    return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleString("en-IN");
}
function toLocalDateTimeInput(value) {
    if (!value) return "";
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return String(value).replace(" ", "T").slice(0, 16);
    const pad = n => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}
function nowForDateTimeInput() { return toLocalDateTimeInput(new Date()); }
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" }[ch]));
}
function showMessage(message, type = "success", containerId = "dashboardStatus") {
    const el = getElement(containerId);
    if (!el) { console[type === "error" ? "error" : "log"](message); return; }
    el.textContent = message;
    el.style.display = "block";
    el.classList.remove("status-success", "status-error", "alert-success", "alert-danger");
    if (el.classList.contains("alert")) el.classList.add(type === "success" ? "alert-success" : "alert-danger");
    else el.classList.add(type === "success" ? "status-success" : "status-error");
}
function showSuccess(message, containerId = "dashboardStatus") { showMessage(message, "success", containerId); }
function showError(message, containerId = "dashboardStatus") { showMessage(message, "error", containerId); }
function hideMessage(containerId = "dashboardStatus") {
    const el = getElement(containerId);
    if (el) { el.style.display = "none"; el.textContent = ""; }
}
function confirmDelete(message = "Are you sure you want to delete this record?") { return window.confirm(message); }
function debounce(callback, delay = 300) {
    let timer;
    return (...args) => { clearTimeout(timer); timer = setTimeout(() => callback(...args), delay); };
}
function setButtonLoading(buttonId, isLoading, loadingText = "Please wait...") {
    const button = getElement(buttonId);
    if (!button) return;
    if (isLoading) {
        if (button.dataset.originalText === undefined) button.dataset.originalText = button.innerHTML;
        button.disabled = true;
        button.innerHTML = `<span class="spinner-border spinner-border-sm" aria-hidden="true"></span> ${escapeHTML(loadingText)}`;
    } else {
        button.disabled = false;
        if (button.dataset.originalText !== undefined) {
            button.innerHTML = button.dataset.originalText;
            delete button.dataset.originalText;
        }
    }
}
function pageChart(id, type, labels, datasets, extra = {}) {
    const canvas = getElement(id);
    if (!canvas || typeof Chart === "undefined") return null;
    if (window.pageCharts[id]) window.pageCharts[id].destroy();
    const isCartesian = ["bar", "line"].includes(type);
    window.pageCharts[id] = new Chart(canvas, {
        type,
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: type !== "bar" || datasets.length > 1 } },
            ...(isCartesian ? { scales: { y: { beginAtZero: true, ticks: { callback: value => formatCurrency(value) } } } } : {}),
            ...extra
        }
    });
    return window.pageCharts[id];
}
function tableMessage(id, message, colspan = 6) {
    const el = getElement(id);
    if (el) el.innerHTML = `<tr><td colspan="${colspan}" class="text-center">${escapeHTML(message)}</td></tr>`;
}
function queryFromDates(startId, endId) {
    const p = new URLSearchParams();
    const start = getElement(startId)?.value;
    const end = getElement(endId)?.value;
    if (start) p.set("start_date", start);
    if (end) p.set("end_date", end);
    return p.toString() ? `?${p.toString()}` : "";
}
function appendQuery(url, params) {
    const query = params instanceof URLSearchParams ? params.toString() : String(params || "").replace(/^\?/, "");
    return query ? `${url}${url.includes("?") ? "&" : "?"}${query}` : url;
}
async function fetchAllSales() {
    const all = [];
    const pageSize = 500;
    let skip = 0;
    while (true) {
        const page = await apiGet(`/api/sales/?skip=${skip}&limit=${pageSize}`);
        if (!Array.isArray(page)) throw new Error("Sales API returned an unexpected response.");
        all.push(...page);
        if (page.length < pageSize) break;
        skip += pageSize;
    }
    return all;
}
async function downloadFile(endpoint, filename) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`);
        if (!response.ok) {
            let message = `Download failed (${response.status}).`;
            try { const data = await response.json(); message = data.detail || data.message || message; } catch (_) {}
            throw new Error(message);
        }
        const blob = await response.blob();
        const objectURL = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = objectURL; link.download = filename;
        document.body.appendChild(link); link.click(); link.remove();
        setTimeout(() => URL.revokeObjectURL(objectURL), 1000);
    } catch (error) { showError(error.message, "reportStatus"); }
}

/* ---------------- SALES PAGE ---------------- */
async function loadSaleFormOptions() {
    const options = await apiGet("/api/sales/options");
    const fill = (id, values, valueOf, labelOf, prompt) => {
        const el = getElement(id); if (!el) return;
        const current = el.value;
        el.innerHTML = `<option value="">${escapeHTML(prompt)}</option>` + values.map(item => `<option value="${escapeHTML(valueOf(item))}">${escapeHTML(labelOf(item))}</option>`).join("");
        if (current && [...el.options].some(option => option.value === current)) el.value = current;
    };
    fill("productName", options.products || [], x => x, x => x, "Select product");
    fill("category", options.categories || [], x => x, x => x, "Select category");
    fill("region", options.regions || [], x => x, x => x, "Select region");
    fill("paymentMethod", options.payment_methods || [], x => x, x => x, "Select payment method");
    fill("salespersonId", options.salespeople || [], x => x.id, x => `${x.id} - ${x.name}`, "Select salesperson");
    fill("customerId", options.customers || [], x => x.id, x => `${x.id} - ${x.name}`, "Select customer");
}
function showSaleFormMessage(message, type = "success") {
    const el = getElement("saleFormMessage"); if (!el) return;
    el.textContent = message;
    el.className = `alert alert-${type === "success" ? "success" : "danger"}`;
    el.style.display = "block";
}
async function loadSalesPage() {
    const rows = await fetchAllSales();
    const body = getElement("salesTableBody"); if (!body) return rows;
    setText("salesRevenue", formatCurrency(rows.reduce((s, r) => s + Number(r.total_amount || 0), 0)));
    setText("salesOrders", formatNumber(rows.length));
    setText("productsSold", formatNumber(rows.reduce((s, r) => s + Number(r.quantity || 0), 0)));
    const search = (getElement("searchSales")?.value || "").trim().toLowerCase();
    const start = getElement("startDate")?.value || "";
    const end = getElement("endDate")?.value || "";
    const filtered = rows.filter(r => {
        const haystack = `${r.id} ${r.product_name || ""} ${r.category || ""} ${r.region || ""} ${r.payment_method || ""}`.toLowerCase();
        const day = String(r.sale_date || "").slice(0, 10);
        return (!search || haystack.includes(search)) && (!start || day >= start) && (!end || day <= end);
    });
    body.innerHTML = filtered.length ? filtered.map(r => `<tr data-sale-row="${r.id}">
        <td>${r.id}</td><td>${escapeHTML(r.product_name)}</td><td>${escapeHTML(r.category)}</td>
        <td>${r.quantity}</td><td>${formatCurrency(r.price)}</td><td>${formatCurrency(r.total_amount)}</td>
        <td>${formatDateTime(r.sale_date)}</td><td>${escapeHTML(r.region || "-")}</td>
        <td><button type="button" class="btn btn-sm btn-outline-primary me-1" data-edit-sale="${r.id}">Edit</button>
        <button type="button" class="btn btn-sm btn-outline-danger" data-delete-sale="${r.id}">Delete</button></td></tr>`).join("") : `<tr><td colspan="9" class="text-center">No sales match your search or date filters.</td></tr>`;
    return rows;
}
function resetSaleForm() {
    const form = getElement("saleForm");
    if (form) form.reset();
    setInputValue("saleId", "");
    setInputValue("saleDate", nowForDateTimeInput());
    const submit = form?.querySelector('[type="submit"]');
    if (submit) submit.textContent = "Save Sale";
}
async function initSalesPage() {
    const body = getElement("salesTableBody"); if (!body) return;
    const form = getElement("saleForm");
    if (getElement("saleDate") && !getElement("saleDate").value) setInputValue("saleDate", nowForDateTimeInput());
    form?.addEventListener("submit", async event => {
        event.preventDefault();
        const id = getElement("saleId")?.value;
        const dateValue = getElement("saleDate")?.value;
        const payload = {
            product_name: getElement("productName")?.value.trim(),
            category: getElement("category")?.value.trim(),
            quantity: Number(getElement("quantity")?.value),
            price: Number(getElement("price")?.value),
            sale_date: dateValue ? `${dateValue}:00` : null,
            salesperson_id: getElement("salespersonId")?.value ? Number(getElement("salespersonId").value) : null,
            customer_id: getElement("customerId")?.value ? Number(getElement("customerId").value) : null,
            region: getElement("region")?.value || null,
            payment_method: getElement("paymentMethod")?.value || null
        };
        if (!payload.product_name || !payload.category || !payload.quantity || !Number.isFinite(payload.price) || payload.price <= 0 || !dateValue) {
            showSaleFormMessage("Please select a product/category and enter a valid quantity, unit price and sale date/time.", "error");
            return;
        }
        const saveButton = form.querySelector('[type="submit"]');
        if (saveButton) { saveButton.disabled = true; saveButton.dataset.label = saveButton.textContent; saveButton.textContent = id ? "Updating..." : "Saving..."; }
        try {
            const saved = id ? await apiPut(`/api/sales/${id}`, payload) : await apiPost("/api/sales/", payload);
            if (!id) { setInputValue("searchSales", ""); setInputValue("startDate", ""); setInputValue("endDate", ""); }
            resetSaleForm();
            await Promise.all([loadSalesPage(), loadSaleFormOptions()]);
            showSaleFormMessage(id ? `Sale #${saved.id} updated successfully.` : `Sale #${saved.id} saved successfully and is now visible in Sales Transactions.`);
            const newRow = getElement("salesTableBody")?.querySelector(`tr[data-sale-row="${saved.id}"]`);
            if (newRow) { newRow.scrollIntoView({ behavior: "smooth", block: "center" }); newRow.classList.add("table-success"); }
            const section = getElement("saleFormSection");
            if (section && window.bootstrap?.Collapse) window.bootstrap.Collapse.getOrCreateInstance(section).hide();
        } catch (error) {
            showSaleFormMessage(error.message || "Sale could not be saved. Check the database connection and selected IDs.", "error");
        } finally {
            if (saveButton) { saveButton.disabled = false; saveButton.textContent = saveButton.dataset.label || (id ? "Update Sale" : "Save Sale"); delete saveButton.dataset.label; }
        }
    });
    body.addEventListener("click", async event => {
        const edit = event.target.closest("[data-edit-sale]");
        const del = event.target.closest("[data-delete-sale]");
        if (edit) {
            try {
                const r = await apiGet(`/api/sales/${edit.dataset.editSale}`);
                await loadSaleFormOptions();
                setInputValue("saleId", r.id); setInputValue("productName", r.product_name);
                setInputValue("category", r.category); setInputValue("quantity", r.quantity);
                setInputValue("price", r.price); setInputValue("saleDate", toLocalDateTimeInput(r.sale_date));
                setInputValue("salespersonId", r.salesperson_id); setInputValue("customerId", r.customer_id);
                setInputValue("region", r.region); setInputValue("paymentMethod", r.payment_method);
                const submit = form?.querySelector('[type="submit"]'); if (submit) submit.textContent = "Update Sale";
                const section = getElement("saleFormSection");
                if (section && window.bootstrap?.Collapse) window.bootstrap.Collapse.getOrCreateInstance(section).show();
                section?.scrollIntoView({ behavior: "smooth", block: "start" });
            } catch (error) { showSaleFormMessage(error.message, "error"); }
        }
        if (del && confirmDelete("Delete this sale permanently?")) {
            try { await apiDelete(`/api/sales/${del.dataset.deleteSale}`); await loadSalesPage(); showSuccess("Sale deleted successfully.", "saleFormMessage"); }
            catch (error) { showSaleFormMessage(error.message, "error"); }
        }
    });
    getElement("filterSalesButton")?.addEventListener("click", async () => {
        if (getElement("startDate")?.value && getElement("endDate")?.value && getElement("startDate").value > getElement("endDate").value) { showSaleFormMessage("Start date must be before or equal to end date.", "error"); return; }
        try { await loadSalesPage(); } catch (error) { showSaleFormMessage(error.message, "error"); }
    });
    getElement("refreshSalesButton")?.addEventListener("click", async () => { try { await loadSalesPage(); } catch (error) { showSaleFormMessage(error.message, "error"); } });
    getElement("searchSales")?.addEventListener("input", debounce(() => loadSalesPage().catch(e => showSaleFormMessage(e.message, "error")), 250));
    getElement("cancelEditButton")?.addEventListener("click", resetSaleForm);
    form?.addEventListener("reset", () => setTimeout(() => { setInputValue("saleId", ""); setInputValue("saleDate", nowForDateTimeInput()); }, 0));
    try { await Promise.all([loadSaleFormOptions(), loadSalesPage()]); }
    catch (error) { showSaleFormMessage(error.message, "error"); tableMessage("salesTableBody", "Unable to load sales. Check the API and MySQL connection.", 9); }
}

/* ---------------- REVENUE PAGE ---------------- */
async function loadRevenuePage() {
    const params = new URLSearchParams();
    const start = getElement("revenueStartDate")?.value; const end = getElement("revenueEndDate")?.value;
    if (start) params.set("start_date", start); if (end) params.set("end_date", end);
    const query = params.toString();
    const [summary, daily, monthly, yearly] = await Promise.all([
        apiGet(appendQuery("/api/revenue/summary", params)),
        apiGet(appendQuery("/api/revenue/daily", params)),
        apiGet(appendQuery("/api/revenue/monthly", params)),
        apiGet(appendQuery("/api/revenue/yearly", params))
    ]);
    setText("totalRevenue", formatCurrency(summary.total_revenue));
    setText("totalOrders", formatNumber(summary.total_orders));
    setText("averageOrderValue", formatCurrency(summary.average_order_value));
    const view = getElement("revenuePeriod")?.value || "daily";
    let rows = daily.map(x => ({ period: x.date, orders: x.orders, revenue: x.revenue }));
    if (view === "monthly") rows = monthly.map(x => ({ period: `${x.year}-${String(x.month).padStart(2, "0")}`, orders: x.orders, revenue: x.revenue }));
    if (view === "yearly") rows = yearly.map(x => ({ period: String(x.year), orders: x.orders, revenue: x.revenue }));
    pageChart("revenueTrendChart", "line", rows.map(x => x.period), [{ label: `${view[0].toUpperCase()}${view.slice(1)} Revenue`, data: rows.map(x => x.revenue), tension: .3 }]);
    pageChart("monthlyRevenueChart", "bar", monthly.map(x => `${x.year}-${String(x.month).padStart(2, "0")}`), [{ label: "Monthly Revenue", data: monthly.map(x => x.revenue) }]);
    pageChart("yearlyRevenueChart", "bar", yearly.map(x => String(x.year)), [{ label: "Yearly Revenue", data: yearly.map(x => x.revenue) }]);
    const total = Number(summary.total_revenue || 0); const dailyTotal = daily.reduce((s, x) => s + Number(x.revenue), 0);
    pageChart("revenueDistributionChart", "doughnut", ["Revenue in selected dates", "Revenue outside selected dates"], [{ data: [dailyTotal, Math.max(0, total - dailyTotal)] }]);
    const table = getElement("revenueTableBody");
    if (table) table.innerHTML = rows.length ? rows.map(x => `<tr><td>${escapeHTML(x.period)}</td><td>${formatNumber(x.orders)}</td><td>${formatCurrency(x.revenue)}</td><td>${formatCurrency(x.orders ? x.revenue / x.orders : 0)}</td></tr>`).join("") : `<tr><td colspan="4" class="text-center">No revenue data for the selected period.</td></tr>`;
}
async function initRevenuePage() {
    if (!getElement("revenueTableBody")) return;
    const refresh = async () => { try {
        if (getElement("revenueStartDate")?.value && getElement("revenueEndDate")?.value && getElement("revenueStartDate").value > getElement("revenueEndDate").value) throw new Error("Start date must be before or equal to end date.");
        await loadRevenuePage();
    } catch (error) { showError(error.message); tableMessage("revenueTableBody", "Unable to load revenue data.", 4); } };
    ["refreshRevenueButton", "applyRevenueFilter", "revenuePeriod"].forEach(id => getElement(id)?.addEventListener(id === "revenuePeriod" ? "change" : "click", refresh));
    await refresh();
}

/* ---------------- ANALYTICS PAGE ---------------- */
async function loadAnalyticsPage() {
    const params = new URLSearchParams();
    const start = getElement("analyticsStartDate")?.value; const end = getElement("analyticsEndDate")?.value;
    if (start) params.set("start_date", start); if (end) params.set("end_date", end);
    const [trends, products, categories, regions] = await Promise.all([
        apiGet(appendQuery("/api/analytics/trends", params)),
        apiGet(appendQuery("/api/analytics/top-products?limit=10", params)),
        apiGet(appendQuery("/api/analytics/top-categories?limit=10", params)),
        apiGet(appendQuery("/api/analytics/regional", params))
    ]);
    setText("analyticsProductsSold", formatNumber(products.reduce((s, x) => s + Number(x.total_quantity || 0), 0)));
    setText("analyticsRevenue", formatCurrency(categories.reduce((s, x) => s + Number(x.total_revenue || 0), 0)));
    setText("topProduct", products[0]?.product_name || "--"); setText("topCategory", categories[0]?.category || "--");
    pageChart("analyticsTrendChart", "line", trends.map(x => x.date), [{ label: "Revenue", data: trends.map(x => x.revenue), tension: .3 }]);
    pageChart("categoryDistributionChart", "doughnut", categories.map(x => x.category), [{ data: categories.map(x => x.total_quantity) }]);
    pageChart("topProductsAnalyticsChart", "bar", products.map(x => x.product_name), [{ label: "Quantity sold", data: products.map(x => x.total_quantity) }]);
    pageChart("categoryRevenueChart", "bar", categories.map(x => x.category), [{ label: "Revenue", data: categories.map(x => x.total_revenue) }]);
    pageChart("regionalSalesChart", "bar", regions.map(x => x.region || "Unknown"), [{ label: "Revenue", data: regions.map(x => x.total_revenue) }]);
    const body = getElement("topProductsTableBody");
    if (body) body.innerHTML = products.length ? products.map((x, i) => `<tr><td>${i + 1}</td><td>${escapeHTML(x.product_name)}</td><td>${formatNumber(x.total_quantity)}</td><td>${formatNumber(x.total_orders)}</td><td>${formatCurrency(x.total_revenue)}</td></tr>`).join("") : `<tr><td colspan="5" class="text-center">No product data for selected dates.</td></tr>`;
}
async function initAnalyticsPage() {
    if (!getElement("analyticsTrendChart")) return;
    const refresh = async () => { try {
        if (getElement("analyticsStartDate")?.value && getElement("analyticsEndDate")?.value && getElement("analyticsStartDate").value > getElement("analyticsEndDate").value) throw new Error("Start date must be before or equal to end date.");
        await loadAnalyticsPage();
    } catch (error) { showError(error.message); } };
    getElement("refreshAnalyticsButton")?.addEventListener("click", refresh);
    getElement("applyAnalyticsFilter")?.addEventListener("click", refresh);
    await refresh();
}

/* ---------------- PERFORMANCE PAGE ---------------- */
async function loadPerformancePage() {
    const params = new URLSearchParams();
    const month = getElement("performanceMonth")?.value; const year = getElement("performanceYear")?.value;
    if (month) params.set("month", month); if (year) params.set("year", year);
    const [individual, teams, targets] = await Promise.all([
        apiGet(appendQuery("/api/performance/individual", params)),
        apiGet(appendQuery("/api/performance/teams", params)),
        apiGet(appendQuery("/api/performance/targets", params))
    ]);
    const totalSales = individual.reduce((s, x) => s + Number(x.total_sales || 0), 0);
    const totalTarget = targets.reduce((s, x) => s + Number(x.target_amount || 0), 0);
    const totalAchieved = targets.reduce((s, x) => s + Number(x.achieved_amount || 0), 0);
    setText("totalSalespersons", formatNumber(individual.length));
    setText("teamRevenue", formatCurrency(totalSales));
    setText("targetAchievement", formatPercentage(totalTarget ? totalAchieved / totalTarget * 100 : (individual.length ? individual.reduce((s, x) => s + Number(x.target_achievement || 0), 0) / individual.length : 0)));
    setText("topPerformer", individual[0]?.name || "--");
    pageChart("individualPerformanceChart", "bar", individual.map(x => x.name), [{ label: "Sales", data: individual.map(x => x.total_sales) }]);
    pageChart("teamPerformanceChart", "bar", teams.map(x => x.team || "Unassigned"), [{ label: "Sales", data: teams.map(x => x.total_sales) }]);
    pageChart("targetAchievementChart", "bar", individual.map(x => x.name), [{ label: "Achievement %", data: individual.map(x => x.target_achievement) }]);
    const renderRows = (id, data, render, cols) => { const el = getElement(id); if (el) el.innerHTML = data.length ? data.map(render).join("") : `<tr><td colspan="${cols}" class="text-center">No records found for selected filter.</td></tr>`; };
    renderRows("individualPerformanceTable", individual, x => `<tr><td>${escapeHTML(x.name)}</td><td>${escapeHTML(x.team || "-")}</td><td>${escapeHTML(x.region || "-")}</td><td>${formatNumber(x.total_orders)}</td><td>${formatCurrency(x.total_sales)}</td><td>${formatPercentage(x.target_achievement)}</td></tr>`, 6);
    renderRows("teamPerformanceTable", teams, x => `<tr><td>${escapeHTML(x.team || "-")}</td><td>${x.team_members}</td><td>${x.total_orders}</td><td>${formatCurrency(x.total_sales)}</td><td>${formatPercentage(x.target_achievement)}</td></tr>`, 5);
    renderRows("salesTargetTable", targets, x => `<tr><td>${escapeHTML(x.salesperson)}</td><td>${x.month}</td><td>${x.year}</td><td>${formatCurrency(x.target_amount)}</td><td>${formatCurrency(x.achieved_amount)}</td><td>${formatPercentage(x.achievement_percentage)}</td><td>${formatCurrency(x.remaining_amount)}</td></tr>`, 7);
}
async function initPerformancePage() {
    if (!getElement("individualPerformanceTable")) return;
    const refresh = async () => { try { await loadPerformancePage(); } catch (error) { showError(error.message); } };
    getElement("refreshPerformanceButton")?.addEventListener("click", refresh);
    getElement("applyPerformanceFilter")?.addEventListener("click", refresh);
    await refresh();
}

/* ---------------- FORECAST PAGE ---------------- */
async function loadForecastPage() {
    const days = Number(getElement("forecastPeriod")?.value || 30);
    const [history, saved, forecast] = await Promise.all([
        apiGet("/api/forecast/history"),
        apiGet("/api/forecast/saved?limit=90"),
        apiGet(`/api/forecast/predict?days=${days}`)
    ]);
    const historicalTotal = history.reduce((s, x) => s + Number(x.total_sales || 0), 0);
    const forecastTotal = forecast.reduce((s, x) => s + Number(x.predicted_sales || 0), 0);
    setText("historicalRevenue", formatCurrency(historicalTotal)); setText("predictedRevenue", formatCurrency(forecastTotal));
    setText("forecastDays", `${days} Days`); setText("forecastModel", "Linear Regression");
    const recent = history.slice(-30);
    pageChart("forecastComparisonChart", "line", [...recent.map(x => x.date), ...forecast.map(x => x.forecast_date)], [{ label: "Historical / Forecast", data: [...recent.map(x => x.total_sales), ...forecast.map(x => x.predicted_sales)], tension: .25 }]);
    pageChart("forecastDistributionChart", "bar", forecast.map(x => x.forecast_date), [{ label: "Predicted sales", data: forecast.map(x => x.predicted_sales) }]);
    pageChart("confidenceIntervalChart", "line", forecast.map(x => x.forecast_date), [{ label: "Lower", data: forecast.map(x => x.confidence_lower) }, { label: "Predicted", data: forecast.map(x => x.predicted_sales) }, { label: "Upper", data: forecast.map(x => x.confidence_upper) }]);
    const historyTable = getElement("forecastHistoryTable");
    if (historyTable) historyTable.innerHTML = recent.slice().reverse().map(x => `<tr><td>${escapeHTML(x.date)}</td><td>${formatCurrency(x.total_sales)}</td></tr>`).join("") || `<tr><td colspan="2">No historical sales found.</td></tr>`;
    const forecastTable = getElement("forecastResultsTable");
    if (forecastTable) forecastTable.innerHTML = forecast.map(x => `<tr><td>${escapeHTML(x.forecast_date)}</td><td>${formatCurrency(x.predicted_sales)}</td><td>${formatCurrency(x.confidence_lower)}</td><td>${formatCurrency(x.confidence_upper)}</td><td>${escapeHTML(x.model_used)}</td></tr>`).join("") || `<tr><td colspan="5">No forecast rows.</td></tr>`;
    const savedTable = getElement("savedForecastTable");
    if (savedTable) savedTable.innerHTML = saved.map(x => `<tr><td>${x.id}</td><td>${escapeHTML(x.forecast_date)}</td><td>${formatCurrency(x.predicted_sales)}</td><td>${formatCurrency(x.confidence_lower)}</td><td>${formatCurrency(x.confidence_upper)}</td><td>${escapeHTML(x.model_used)}</td></tr>`).join("") || `<tr><td colspan="6">No saved forecasts yet.</td></tr>`;
    return forecast;
}
async function initForecastPage() {
    if (!getElement("forecastResultsTable")) return;
    const refresh = async () => { try { await loadForecastPage(); } catch (error) { showError(error.message, "forecastMessage"); } };
    getElement("refreshForecastButton")?.addEventListener("click", refresh);
    getElement("generateForecastButton")?.addEventListener("click", async () => {
        const button = getElement("generateForecastButton"); if (button) button.disabled = true;
        try { await loadForecastPage(); showSuccess("Forecast generated successfully from historical sales.", "forecastMessage"); }
        catch (error) { showError(error.message, "forecastMessage"); }
        finally { if (button) button.disabled = false; }
    });
    getElement("saveForecastButton")?.addEventListener("click", async () => {
        const button = getElement("saveForecastButton"); if (button) button.disabled = true;
        try {
            const days = Number(getElement("forecastPeriod")?.value || 30);
            const result = await apiPost(`/api/forecast/save?days=${days}`, {});
            showSuccess(`${result.saved_records} forecast records saved.`, "forecastMessage");
            await loadForecastPage();
        } catch (error) { showError(error.message, "forecastMessage"); }
        finally { if (button) button.disabled = false; }
    });
    await refresh();
}

/* ---------------- REPORTS PAGE ---------------- */
async function loadReportsPage() {
    const sales = await fetchAllSales();
    const start = getElement("reportStartDate")?.value || ""; const end = getElement("reportEndDate")?.value || "";
    const filtered = sales.filter(x => { const d = String(x.sale_date || "").slice(0, 10); return (!start || d >= start) && (!end || d <= end); });
    const body = getElement("reportPreviewTable");
    if (body) body.innerHTML = filtered.slice(0, 100).map(x => `<tr><td>${x.id}</td><td>${escapeHTML(x.product_name)}</td><td>${escapeHTML(x.category)}</td><td>${x.salesperson_id ?? "-"}</td><td>${x.quantity}</td><td>${formatCurrency(x.total_amount)}</td><td>${formatDate(x.sale_date)}</td></tr>`).join("") || `<tr><td colspan="7" class="text-center">No sales for selected date range.</td></tr>`;
    setText("availableReports", "2"); setText("pdfReportCount", "PDF"); setText("excelReportCount", "XLSX");
    setText("reportStatus", `${filtered.length} sales records match the current preview filter. The download buttons use this same date range.`);
}
function reportDownloadUrl(format) {
    const params = new URLSearchParams();
    const start = getElement("reportStartDate")?.value; const end = getElement("reportEndDate")?.value;
    if (start) params.set("start_date", start); if (end) params.set("end_date", end);
    return appendQuery(`/api/reports/${format}`, params);
}
async function downloadReport(format) {
    if (getElement("reportStartDate")?.value && getElement("reportEndDate")?.value && getElement("reportStartDate").value > getElement("reportEndDate").value) {
        showError("Start date must be before or equal to end date.", "reportStatus"); return;
    }
    const filename = format === "pdf" ? "sales_report.pdf" : "sales_report.xlsx";
    await downloadFile(reportDownloadUrl(format), filename);
}
async function initReportsPage() {
    if (!getElement("reportPreviewTable")) return;
    const refresh = async () => { try {
        if (getElement("reportStartDate")?.value && getElement("reportEndDate")?.value && getElement("reportStartDate").value > getElement("reportEndDate").value) throw new Error("Start date must be before or equal to end date.");
        await loadReportsPage();
    } catch (error) { showError(error.message, "reportStatus"); } };
    getElement("refreshReportsButton")?.addEventListener("click", refresh);
    getElement("reportStartDate")?.addEventListener("change", refresh); getElement("reportEndDate")?.addEventListener("change", refresh);
    getElement("downloadPdfButton")?.addEventListener("click", () => downloadReport("pdf"));
    getElement("downloadExcelButton")?.addEventListener("click", () => downloadReport("excel"));
    await refresh();
}

/* ---------------- STARTUP ---------------- */
document.addEventListener("DOMContentLoaded", () => {
    apiGet("/health").catch(error => console.error("API health check failed:", error));
    initSalesPage(); initRevenuePage(); initAnalyticsPage(); initPerformancePage(); initForecastPage(); initReportsPage();
});
