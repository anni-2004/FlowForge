import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

# Does not override variables already set in the real environment.
load_dotenv()


def _read_env(name: str) -> str | None:
    value = os.environ.get(name)
    if value is None:
        return None
    value = value.strip()
    if not value:
        raise ValueError(f"{name} must not be empty")
    return value


@dataclass(frozen=True)
class Settings:
    app_name: str
    database_url: str | None = field(repr=False)
    redis_url: str | None = field(repr=False)

    def require_database_url(self) -> str:
        if self.database_url is None:
            raise RuntimeError(
                "DATABASE_URL is not set; copy .env.example to .env and fill it in"
            )
        return self.database_url

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=_read_env("APP_NAME") or "FlowForge",
            database_url=_read_env("DATABASE_URL"),
            redis_url=_read_env("REDIS_URL"),
        )