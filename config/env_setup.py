import os
from dataclasses import dataclass
from pathlib import Path


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def _load_dotenv() -> None:
    if not ENV_FILE.exists():
        return

    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_dotenv()


@dataclass
class EnvConfig:
    environment: str
    base_url: str
    api_token: str | None = None


def load_config() -> EnvConfig:
    environment = os.getenv("APP_ENV", "dev").lower()
    base_url = os.getenv("API_BASE_URL")
    token = os.getenv("API_TOKEN")

    if not base_url:
        defaults = {
            "dev": "https://reqres.in/api",
            "stg": "https://reqres.in/api",
            "prod": "https://reqres.in/api",
        }
        base_url = defaults.get(environment, defaults["dev"])

    return EnvConfig(environment=environment, base_url=base_url, api_token=token)
