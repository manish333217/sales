
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import models
from app.routers import (
    analytics,
    custom_dashboard,
    forecast,
    performance,
    realtime,
    reports,
    revenue,
    sales,
)


# ==========================================
# PROJECT DIRECTORIES
# ==========================================

# app directory containing main.py
BASE_DIR = Path(__file__).resolve().parent

# Static and template directories inside app
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


# ==========================================
# VERIFY DIRECTORIES
# ==========================================

if not STATIC_DIR.is_dir():
    raise RuntimeError(
        f"Static directory not found: {STATIC_DIR}"
    )

if not TEMPLATES_DIR.is_dir():
    raise RuntimeError(
        f"Templates directory not found: {TEMPLATES_DIR}"
    )


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Sales Analytics Dashboard",
    description="Complete Sales Analytics and CRM Platform",
    version="1.0.0",
)


# ==========================================
# JINJA2 TEMPLATE CONFIGURATION
# ==========================================

templates = Jinja2Templates(
    directory=str(TEMPLATES_DIR)
)


# ==========================================
# STATIC FILE CONFIGURATION
# ==========================================

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static",
)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(sales.router)
app.include_router(revenue.router)
app.include_router(analytics.router)
app.include_router(performance.router)
app.include_router(forecast.router)
app.include_router(reports.router)
app.include_router(realtime.router)
app.include_router(custom_dashboard.router)


# ==========================================
# COMMON HTML RENDERING FUNCTION
# ==========================================

def render_page(request: Request, page: str):
    return templates.TemplateResponse(
        request=request,
        name=page,
        context={"request": request},
    )


# ==========================================
# HOME PAGE
# ==========================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return render_page(request, "index.html")


# ==========================================
# MAIN DASHBOARD PAGE
# ==========================================

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return render_page(request, "dashboard.html")


# ==========================================
# SALES MANAGEMENT PAGE
# ==========================================

@app.get("/sales-page", response_class=HTMLResponse)
def sales_page(request: Request):
    return render_page(request, "sales.html")


# ==========================================
# REVENUE DASHBOARD PAGE
# ==========================================

@app.get("/revenue-page", response_class=HTMLResponse)
def revenue_page(request: Request):
    return render_page(request, "revenue.html")


# ==========================================
# SALES ANALYTICS PAGE
# ==========================================

@app.get("/analytics-page", response_class=HTMLResponse)
def analytics_page(request: Request):
    return render_page(request, "analytics.html")


# ==========================================
# TEAM PERFORMANCE PAGE
# ==========================================

@app.get("/performance-page", response_class=HTMLResponse)
def performance_page(request: Request):
    return render_page(request, "performance.html")


# ==========================================
# SALES FORECASTING PAGE
# ==========================================

@app.get("/forecast-page", response_class=HTMLResponse)
def forecast_page(request: Request):
    return render_page(request, "forecast.html")


# ==========================================
# REPORTS PAGE
# ==========================================

@app.get("/reports-page", response_class=HTMLResponse)
def reports_page(request: Request):
    return render_page(request, "reports.html")


# ==========================================
# CUSTOM DASHBOARD PAGE
# ==========================================

@app.get("/custom-dashboard-page", response_class=HTMLResponse)
def custom_dashboard_page(request: Request):
    return render_page(request, "custom_dashboard.html")


# ==========================================
# REAL-TIME UPDATES PAGE
# ==========================================

@app.get("/realtime-page", response_class=HTMLResponse)
def realtime_page(request: Request):
    return render_page(request, "realtime.html")


# ==========================================
# HEALTH CHECK API
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Sales Analytics Dashboard",
    }


# ==========================================
# APPLICATION INFORMATION API
# ==========================================

@app.get("/api/info")
def application_info():
    return {
        "project": "Sales Analytics Dashboard",
        "framework": "FastAPI",
        "database": "MySQL",
        "features": [
            "Sales Management",
            "Revenue Dashboard",
            "Sales Analytics",
            "Team Performance",
            "Sales Forecasting",
            "Data Visualization",
            "PDF and Excel Reports",
            "Real-Time WebSocket Updates",
            "Custom Dashboards",
        ],
    }
