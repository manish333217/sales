# Sales Analytics Dashboard

A full-stack Sales Analytics Dashboard built with FastAPI, SQLAlchemy, MySQL, Jinja2, Bootstrap 5, JavaScript, and Chart.js.

## Pages and working features

- **Home and Dashboard:** automatic KPI loading, revenue trends, monthly revenue, product and category charts, refresh.
- **Sales:** automatically populated product/category/region/payment/person/customer choices; add, list, search, date filter, refresh, edit, delete; a saved sale is reloaded into the transaction table and highlighted.
- **Revenue:** summary KPIs, daily/monthly/yearly views, date filters, charts and detail table.
- **Analytics:** sales trends, top products, categories, and regions with date filters.
- **Performance:** individual/team metrics, targets, month/year filters.
- **Forecast:** historical data, generated predictions, confidence ranges, and save forecasts.
- **Reports:** live report preview and date-filtered PDF/Excel exports.
- **Custom Dashboard:** widget preview, save, search, activate and delete layouts.
- **Real-Time:** WebSocket connect/disconnect, test messages, event log and clear-log action.

The UI reads existing values from the configured MySQL database. The Add Sale form dropdowns are populated from existing sales, salespeople and customers; you do not need to type existing product or customer IDs manually.

## Important: keep your existing database settings

This repaired ZIP deliberately does **not** contain your `.env` file because it may contain your private MySQL password.

1. Extract this ZIP into a new folder.
2. Copy the **existing `.env` file** from your previous `sales_analytics` project folder into the new extracted `sales_analytics` folder. Do not use placeholder values from `.env.example` when you already have a working `.env`.
3. Your `.env` should continue pointing to your existing database (`sales_analytics_db`). Do not import `database.sql` when your existing database already contains your sales records.

`.env.example` is only a template for a new setup. Never upload `.env` publicly.

## Windows setup (Python 3.12 / 3.13)

Open PowerShell or the VS Code terminal in this project folder.

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Start the website:

```powershell
python -m uvicorn app.main:app --reload
```

Open these addresses:

- Home: http://127.0.0.1:8000/
- Dashboard: http://127.0.0.1:8000/dashboard
- Sales: http://127.0.0.1:8000/sales-page
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

You can also run `setup_and_run_windows.bat` after copying your existing `.env` into the project folder. It creates the virtual environment if needed, installs requirements, and starts FastAPI.

## Database backup

`database.sql` is an optional backup of the database dump supplied with the project. It contains `DROP TABLE IF EXISTS` statements. Importing it into an existing database replaces the matching tables and data. **Do not import it if your current MySQL database already contains the records you need.**

If a fresh restore is genuinely needed, first back up the target database, then create/select `sales_analytics_db` and import the file using MySQL Workbench or the MySQL command line.

## Automated verification

Run:

```powershell
python -m pytest -q
```

The included API tests use an isolated in-memory SQLite database. They do not change your MySQL records. The repaired source was also checked with a browser interaction smoke test using mocked HTTP/WebSocket responses for the UI. The browser test exercised sale creation/visibility/edit/delete, dashboard refresh, revenue and analytics filters, performance filters, forecast generate/save, PDF/Excel download actions, custom-dashboard save/activate/delete, and real-time connect/send/clear/disconnect.

The browser interaction smoke test verifies frontend event wiring and page rendering; it does **not** substitute for a live test using your own Windows MySQL account. Confirm the real database connection on your computer after copying your `.env`.

## Project structure

```text
sales_analytics/
├── alembic/
├── app/
│   ├── routers/
│   ├── static/css/
│   ├── static/js/
│   ├── templates/
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── seed_data.py
├── tests/
├── database.sql
├── requirements.txt
├── .env.example
├── README.md
└── setup_and_run_windows.bat
```

## Internship reference

- Task ID: `PY-CRM-002`
- Student code: `DAS-CRM-002`
- Submission page: https://www.freeinternships.in/blog/
