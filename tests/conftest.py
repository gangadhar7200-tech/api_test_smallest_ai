import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from api_clients import SmallestAIClient, UsersClient
from config.env_setup import load_config
from utils.logger import get_logger


@pytest.fixture(scope="session")
def app_config():
    return load_config()


@pytest.fixture(scope="session")
def api_request_context(app_config):
    with sync_playwright() as playwright:
        request_context = playwright.request.new_context(base_url=app_config.base_url)
        yield request_context
        request_context.dispose()


@pytest.fixture(scope="session")
def users_client(api_request_context, app_config):
    logger = get_logger("api_tests", log_file="outputs/logs/test_run.log")
    return UsersClient(api_request_context, app_config.base_url, logger=logger)


@pytest.fixture(scope="session")
def smallest_ai_client():
    return SmallestAIClient(
        base_url=os.getenv("SMALLEST_AI_BASE_URL", "https://api.smallest.ai/waves/v1"),
        authorization=os.getenv("SMALLEST_AI_AUTHORIZATION"),
    )


@pytest.fixture(scope="session")
def payloads():
    payload_path = Path(__file__).resolve().parent.parent / "data" / "payloads.json"
    with payload_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    output_dir = Path("outputs")
    (output_dir / "logs").mkdir(parents=True, exist_ok=True)
    (output_dir / "traces").mkdir(parents=True, exist_ok=True)
    (output_dir / "reports").mkdir(parents=True, exist_ok=True)
