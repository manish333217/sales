# Update notes

## Corrected
- Restored `app/main.py` as the FastAPI application entry point. The test code had been pasted into this file in the uploaded ZIP.
- Created a complete pytest suite under `tests/`.
- Added isolated in-memory SQLite fixtures so automated tests do not modify the configured MySQL database.
- Added an optional `DATABASE_URL` override to `app/database.py`; normal local configuration still uses MySQL settings from `.env`.
- Corrected forecasting date normalization so MySQL date values and SQLite date strings are both handled.
- Fixed the Custom Dashboard builder payload to send the JSON object required by the API.
- Custom Dashboard responses now include the saved builder description, visibility, and refresh interval.
- New active dashboards deactivate the previous active dashboard for the same user.
- Added `httpx` to `requirements.txt`, `.env.example`, `.gitignore`, and `README.md`.

## Verification
- pytest: 44 passed.
- Python source compile check: passed.
- Node syntax checks: passed for all four JavaScript files.
- `app/static/css/style.css`: byte-for-byte unchanged.

## Important
The original `.env` file is intentionally not included in this ZIP because it contains private database and API credentials. Keep your local `.env` file safe; if you replace your entire project folder, recreate `.env` from `.env.example` with your own settings.
