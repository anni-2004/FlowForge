from fastapi import FastAPI

from app.config import Settings

app = FastAPI(title=Settings.from_env().app_name)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}