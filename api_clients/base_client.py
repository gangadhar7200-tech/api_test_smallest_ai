import logging
from typing import Any

from playwright.sync_api import APIRequestContext


class BaseAPIClient:
    def __init__(self, request_context: APIRequestContext, base_url: str, logger: logging.Logger | None = None):
        self.request_context = request_context
        self.base_url = base_url.rstrip("/")
        self.logger = logger or logging.getLogger(__name__)

    def _request(self, method: str, path: str, **kwargs: Any):
        url = f"{self.base_url}/{path.lstrip('/')}"
        self.logger.info("Making %s request to %s", method.upper(), url)
        response = self.request_context.fetch(url, method=method, **kwargs)
        self.logger.info("Response status: %s", response.status)
        return response

    def get(self, path: str, **kwargs: Any):
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any):
        return self._request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any):
        return self._request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any):
        return self._request("DELETE", path, **kwargs)
