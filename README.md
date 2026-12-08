# FlowForge

A multi-tenant distributed job execution platform, currently in its initial setup.

Create an isolated environment with `python -m venv .venv`. On Windows, install
dependencies with `.venv\Scripts\python -m pip install -r requirements.txt` and
start the API with `.venv\Scripts\python -m uvicorn app.main:app`. Run tests with
`.venv\Scripts\python -m pytest tests\test_health.py -v`.

Configuration is read from environment variables: `APP_NAME` defaults to
`FlowForge`; `DATABASE_URL` and `REDIS_URL` are optional until their services
are integrated. Set values must not be blank. Do not commit credentials.

`GET /health` returns `{"status": "ok"}` as a liveness check; it does not
check PostgreSQL or Redis availability.