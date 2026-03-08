"""Configuration loader for OpenProject tool."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    url: str
    api_token: str

    @property
    def base_url(self) -> str:
        return self.url.rstrip("/") + "/api/v3"

    @property
    def auth(self) -> tuple[str, str]:
        return ("apikey", self.api_token)


def load_config() -> Config:
    url = os.environ.get("OPENPROJECT_URL", "").strip()
    token = os.environ.get("OPENPROJECT_API_TOKEN", "").strip()

    if not url:
        raise RuntimeError(
            "OPENPROJECT_URL is not set. "
            "Add it to your .env file: OPENPROJECT_URL=https://your-instance.openproject.com"
        )
    if not token:
        raise RuntimeError(
            "OPENPROJECT_API_TOKEN is not set. "
            "Add it to your .env file: OPENPROJECT_API_TOKEN=your_personal_token"
        )

    return Config(url=url, api_token=token)
