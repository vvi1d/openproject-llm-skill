"""Configuration loading from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _find_env_file() -> Path | None:
    """Walk up from cwd to find the nearest .env file."""
    current = Path.cwd()
    for parent in [current, *current.parents]:
        candidate = parent / ".env"
        if candidate.is_file():
            return candidate
    # Also check home config dir
    home_env = Path.home() / ".config" / "openproject-tool" / ".env"
    if home_env.is_file():
        return home_env
    return None


def load_config() -> "Config":
    env_file = _find_env_file()
    if env_file:
        load_dotenv(env_file, override=False)

    base_url = os.environ.get("OPENPROJECT_BASE_URL", "").rstrip("/")
    api_key = os.environ.get("OPENPROJECT_API_KEY", "")

    errors: list[str] = []
    if not base_url:
        errors.append("OPENPROJECT_BASE_URL is not set")
    if not api_key:
        errors.append("OPENPROJECT_API_KEY is not set")

    if errors:
        raise ConfigError(
            "Missing required environment variables:\n"
            + "\n".join(f"  • {e}" for e in errors)
            + "\n\nCreate a .env file with OPENPROJECT_BASE_URL and OPENPROJECT_API_KEY."
        )

    return Config(base_url=base_url, api_key=api_key)


@dataclass(frozen=True)
class Config:
    base_url: str
    api_key: str

    @property
    def api_root(self) -> str:
        return f"{self.base_url}/api/v3"


class ConfigError(RuntimeError):
    pass
