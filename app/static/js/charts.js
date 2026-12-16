/* ---------- CHART REGISTRY ---------- */

const dashboardCharts = {};

const CHART_COLORS = {
    blue: "#559BD8",
    lightBlue: "#B9DEFF",
    lavender: "#A995E8",
    mint: "#62BD91",
    peach: "#F2A982",
    pink: "#E59AB8",
    navy: "#203A63",
    gray: "#94A3B8"
};

const CHART_PALETTE = [
    CHART_COLORS.blue,
    CHART_COLORS.lavender,
    CHART_COLORS.mint,
    CHART_COLORS.peach,
    CHART_COLORS.pink,
    CHART_COLORS.lightBlue,
    CHART_COLORS.navy
];


/* ---------- COMMON CHART OPTIONS ---------- */

function getCommonChartOptions(title = "") {
    return {
        responsive: true,
        maintainAspectRatio: false,

        interaction: {
            intersect: false,
            mode: "index"
        },

        plugins: {
            legend: {
                display: true,
                position: "bottom",
                labels: {
                    color: CHART_COLORS.navy,
                    usePointStyle: true,
                    padding: 18
                }
            },

            title: {
                display: Boolean(title),
                text: title,
                color: CHART_COLORS.navy,
                font: {
                    size: 16,
                    weight: "bold"
                }
            },

            tooltip: {
                enabled: true,
                backgroundColor: CHART_COLORS.navy,
                titleColor: "#FFFFFF",
                bodyColor: "#FFFFFF",
                padding: 12
            }
        },

        scales: {
            x: {
                ticks: {
                    color: CHART_COLORS.navy
                },
                grid: {
                    color: "rgba(32, 58, 99, 0.06)"
                }
            },

            y: {
                beginAtZero: true,
                ticks: {
                    color: CHART_COLORS.navy
                },
                grid: {
                    color: "rgba(32, 58, 99, 0.06)"
                }
            }
        }
    };
}


/* ---------- DESTROY EXISTING CHART ---------- */

function destroyChart(canvasId) {
    if (dashboardCharts[canvasId]) {
        dashboardCharts[canvasId].destroy();
        delete dashboardCharts[canvasId];
    }
}


/* ---------- CREATE CHART ---------- */

function createDashboardChart(canvasId, type, data, options = {}) {
    const canvas = document.getElementById(canvasId);

    if (!canvas) {
        console.warn(`Chart canvas not found: ${canvasId}`);
        return null;
    }

    if (typeof Chart === "undefined") {
        console.error("Chart.js is not loaded.");
        return null;
    }

    destroyChart(canvasId);

    const chart = new Chart(canvas, {
        type,
        data,
        options: {
            ...getCommonChartOptions(),
            ...options
        }
    });

    dashboardCharts[canvasId] = chart;

    return chart;
}


/* ---------- CREATE LINE CHART ---------- */

function createLineChart(
    canvasId,
    labels,
    datasets,
    title = "Sales Trend",
    currency = false
) {
    const chartDatasets = datasets.map((dataset, index) => ({
        label: dataset.label,
        data: dataset.data,

        borderColor:
            dataset.color || CHART_PALETTE[index % CHART_PALETTE.length],

        backgroundColor:
            dataset.backgroundColor ||
            `${dataset.color || CHART_PALETTE[index % CHART_PALETTE.length]}33`,

        borderWidth: 2,
        tension: 0.35,
        fill: dataset.fill ?? false,
        pointRadius: 3,
        pointHoverRadius: 6
    }));

    const options = getCommonChartOptions(title);

    options.scales.y.ticks.callback = function (value) {
        return currency ? formatCurrency(value) : formatNumber(value);
    };

    return createDashboardChart(
        canvasId,
        "line",
        {
            labels,
            datasets: chartDatasets
        },
        options
    );
}


/* ---------- CREATE BAR CHART ---------- */

function createBarChart(
    canvasId,
    labels,
    datasets,
    title = "Sales Comparison",
    currency = false
) {
    const chartDatasets = datasets.map((dataset, index) => ({
        label: dataset.label,
        data: dataset.data,

        backgroundColor:
            dataset.backgroundColor ||
            CHART_PALETTE[index % CHART_PALETTE.length],

        borderColor:
            dataset.borderColor ||
            CHART_PALETTE[index % CHART_PALETTE.length],

        borderWidth: 1,
        borderRadius: 6,
        maxBarThickness: 55
    }));

    const options = getCommonChartOptions(title);

    options.scales.y.ticks.callback = function (value) {
        return currency ? formatCurrency(value) : formatNumber(value);
    };

    return createDashboardChart(
        canvasId,
        "bar",
        {
            labels,
            datasets: chartDatasets
        },
        options
    );
}


/* ---------- CREATE DOUGHNUT CHART ---------- */

function createDoughnutChart(
    canvasId,
    labels,
    values,
    title = "Distribution"
) {
    const options = {
        responsive: true,
        maintainAspectRatio: false,

        plugins: {
            legend: {
                position: "bottom",
                labels: {
                    color: CHART_COLORS.navy,
                    padding: 18,
                    usePointStyle: true
                }
            },

            title: {
                display: Boolean(title),
                text: title,
                color: CHART_COLORS.navy
            },

            tooltip: {
                backgroundColor: CHART_COLORS.navy
            }
        }
    };

    return createDashboardChart(
        canvasId,
        "doughnut",
        {
            labels,
            datasets: [{
                data: values,
                backgroundColor: CHART_PALETTE,
                borderColor: "#EDEAFF",
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options
    );
}


/* ---------- CREATE PIE CHART ---------- */

function createPieChart(
    canvasId,
    labels,
    values,
    title = "Category Distribution"
) {
    return createDashboardChart(
        canvasId,
        "pie",
        {
            labels,
            datasets: [{
                data: values,
                backgroundColor: CHART_PALETTE,
                borderColor: "#EDEAFF",
                borderWidth: 3
            }]
        },
        {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    position: "bottom"
                },

                title: {
                    display: Boolean(title),
                    text: title,
                    color: CHART_COLORS.navy
                }
            }
        }
    );
}


/* ---------- CREATE MIXED COMPARISON CHART ---------- */

function createComparisonChart(
    canvasId,
    labels,
    actualValues,
    targetValues,
    title = "Actual vs Target"
) {
    return createDashboardChart(
        canvasId,
        "bar",
        {
            labels,

            datasets: [
                {
                    label: "Actual",
                    data: actualValues,
                    backgroundColor: CHART_COLORS.blue,
                    borderRadius: 5
                },
                {
                    label: "Target",
                    data: targetValues,
                    backgroundColor: CHART_COLORS.peach,
                    borderRadius: 5
                }
            ]
        },
        getCommonChartOptions(title)
    );
}


/* ---------- UPDATE CHART DATA ---------- */

function updateChartData(canvasId, labels, datasets) {
    const chart = dashboardCharts[canvasId];

    if (!chart) {
        console.warn(`Chart not initialized: ${canvasId}`);
        return;
    }

    chart.data.labels = labels;
    chart.data.datasets = datasets;

    chart.update();
}


/* ---------- UPDATE SINGLE DATASET ---------- */

function updateSingleChartDataset(canvasId, datasetIndex, values) {
    const chart = dashboardCharts[canvasId];

    if (!chart || !chart.data.datasets[datasetIndex]) {
        return;
    }

    chart.data.datasets[datasetIndex].data = values;

    chart.update();
}


/* ---------- CLEAR CHART ---------- */

function clearChart(canvasId) {
    const chart = dashboardCharts[canvasId];

    if (!chart) {
        return;
    }

    chart.data.labels = [];

    chart.data.datasets.forEach(dataset => {
        dataset.data = [];
    });

    chart.update();
}


/* ---------- REVENUE TREND CHART ---------- */

function renderRevenueTrendChart(labels, revenueValues) {
    return createLineChart(
        "revenueTrendChart",
        labels,
        [{
            label: "Revenue",
            data: revenueValues,
            color: CHART_COLORS.blue,
            fill: true
        }],
        "Revenue Trend",
        true
    );
}


/* ---------- PRODUCT PERFORMANCE CHART ---------- */

function renderProductChart(labels, salesValues) {
    return createBarChart(
        "topProductsAnalyticsChart",
        labels,
        [{
            label: "Products Sold",
            data: salesValues,
            backgroundColor: CHART_COLORS.lavender
        }],
        "Top Products"
    );
}


/* ---------- CATEGORY DISTRIBUTION CHART ---------- */

function renderCategoryChart(labels, values) {
    return createDoughnutChart(
        "categoryDistributionChart",
        labels,
        values,
        "Category Distribution"
    );
}


/* ---------- TEAM PERFORMANCE CHART ---------- */

function renderTeamPerformanceChart(labels, salesValues) {
    return createBarChart(
        "teamPerformanceChart",
        labels,
        [{
            label: "Sales",
            data: salesValues,
            backgroundColor: CHART_COLORS.mint
        }],
        "Team Performance",
        true
    );
}


/* ---------- INDIVIDUAL PERFORMANCE CHART ---------- */

function renderIndividualPerformanceChart(labels, salesValues) {
    return createBarChart(
        "individualPerformanceChart",
        labels,
        [{
            label: "Individual Sales",
            data: salesValues,
            backgroundColor: CHART_COLORS.blue
        }],
        "Individual Performance",
        true
    );
}


/* ---------- FORECAST CHART ---------- */

function renderForecastChart(
    labels,
    historicalValues,
    predictedValues
) {
    return createDashboardChart(
        "forecastComparisonChart",
        "line",
        {
            labels,

            datasets: [
                {
                    label: "Historical Revenue",
                    data: historicalValues,
                    borderColor: CHART_COLORS.blue,
                    backgroundColor: CHART_COLORS.lightBlue,
                    tension: 0.3
                },
                {
                    label: "Predicted Revenue",
                    data: predictedValues,
                    borderColor: CHART_COLORS.mint,
                    backgroundColor: CHART_COLORS.mint,
                    borderDash: [6, 4],
                    tension: 0.3
                }
            ]
        },
        {
            ...getCommonChartOptions("Historical vs Predicted Revenue"),

            scales: {
                ...getCommonChartOptions().scales,

                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => formatCurrency(value)
                    }
                }
            }
        }
    );
}


/* ---------- REGIONAL SALES CHART ---------- */

function renderRegionalSalesChart(labels, values) {
    return createBarChart(
        "regionalSalesChart",
        labels,
        [{
            label: "Regional Revenue",
            data: values,
            backgroundColor: CHART_COLORS.peach
        }],
        "Regional Sales",
        true
    );
}


/* ---------- LIVE REVENUE CHART ---------- */

function renderLiveRevenueChart(labels, values) {
    return createLineChart(
        "liveRevenueChart",
        labels,
        [{
            label: "Live Revenue",
            data: values,
            color: CHART_COLORS.mint,
            fill: true
        }],
        "Live Revenue Activity",
        true
    );
}


/* ---------- DESTROY ALL DASHBOARD CHARTS ---------- */

function destroyAllCharts() {
    Object.keys(dashboardCharts).forEach(canvasId => {
        destroyChart(canvasId);
    });
}


/* ---------- CHART INITIALIZATION ---------- */

document.addEventListener("DOMContentLoaded", () => {
    console.log("Sales Analytics Charts module loaded.");
});