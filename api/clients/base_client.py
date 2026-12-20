"""Thin, reusable wrapper around ``requests.Session``.

* one session per client (connection pooling, shared headers)
* transient-infrastructure retries (502/503/504, connection errors) so a
  hiccup of the shared public sandbox is not reported as a product defect;
  application errors such as 4xx/500 are never retried
* every request/response is logged and attached to the Allure report
"""

from __future__ import annotations

import json
from typing import Any

import allure
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import settings
from utils.logger import get_logger


class BaseClient:
    def __init__(self, base_url: str | None = None, timeout: float | None = None) -> None:
        self.base_url = (base_url or settings.api_base_url).rstrip("/")
        self.timeout = timeout or settings.api_timeout_s
        self.log = get_logger(type(self).__name__)
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json", "Accept": "application/json"})
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=(502, 503, 504),
            allowed_methods=None,  # retry every verb: only gateway errors are retried
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url}/{path.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)
        self.log.info("%s %s", method, url)
        try:
            response = self.session.request(method, url, **kwargs)
        except requests.RequestException as exc:
            self.log.error("%s %s failed: %s", method, url, exc)
            raise
        self.log.info("-> %s (%.0f ms)", response.status_code, response.elapsed.total_seconds() * 1000)
        self._attach(method, url, kwargs, response)
        return response

    @staticmethod
    def _attach(method: str, url: str, kwargs: dict[str, Any], response: requests.Response) -> None:
        body = kwargs.get("json", kwargs.get("data"))
        request_text = f"{method} {url}\n"
        if body is not None:
            request_text += "\n" + (json.dumps(body, indent=2) if not isinstance(body, (str, bytes)) else str(body))
        allure.attach(request_text, name=f"Request {method} {url}", attachment_type=allure.attachment_type.TEXT)
        try:
            allure.attach(
                json.dumps(response.json(), indent=2),
                name=f"Response {response.status_code}",
                attachment_type=allure.attachment_type.JSON,
            )
        except ValueError:  # non-JSON body (e.g. "Created", "Not Found")
            allure.attach(
                f"HTTP {response.status_code}\n\n{response.text}",
                name=f"Response {response.status_code}",
                attachment_type=allure.attachment_type.TEXT,
            )

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    def close(self) -> None:
        self.session.close()
