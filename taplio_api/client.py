"""Small HTTP client for the Taplio REST API (https://api.taplio.com/v1).

Every successful response is wrapped in {"data": ..., "meta": ...} and every error in
{"error": {"code", "message", "details"}}. The API rejects empty optional query values,
so they are dropped here before the request goes out.
"""

from __future__ import annotations

import json
from typing import Any

import requests

BASE_URL = "https://api.taplio.com/v1"
SOURCE_HEADER = "dify"
USER_AGENT = "taplio-dify-plugin/0.1.0"
TIMEOUT_SECONDS = 30


class TaplioError(Exception):
    """An error returned by the Taplio API, with a message safe to show to the user."""

    def __init__(self, message: str, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return isinstance(value, (list, tuple)) and not value


def build_query(params: dict[str, Any] | None) -> list[tuple[str, str]]:
    """Turn a dict into query pairs. Lists become repeated keys (the only list format
    the API accepts) and empty values are left out."""
    pairs: list[tuple[str, str]] = []
    for key, value in (params or {}).items():
        if _is_empty(value):
            continue
        values = value if isinstance(value, (list, tuple)) else [value]
        for item in values:
            if _is_empty(item):
                continue
            if isinstance(item, bool):
                item = "true" if item else "false"
            pairs.append((key, str(item).strip()))
    return pairs


def _error_message(response: requests.Response) -> tuple[str, str | None]:
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        err = body["error"]
        message = str(err.get("message") or "").strip()
        details = err.get("details")
        if details:
            text = details if isinstance(details, str) else json.dumps(details, ensure_ascii=False)
            message = f"{message} ({text})" if message else text
        return message or f"HTTP {response.status_code}", err.get("code")
    if response.status_code == 401:
        return "The Taplio API key is missing or invalid.", "unauthorized"
    return f"Taplio API returned HTTP {response.status_code}.", None


class TaplioClient:
    def __init__(self, api_key: str, session: requests.Session | None = None):
        api_key = (api_key or "").strip()
        if not api_key:
            raise TaplioError("A Taplio API key is required. Find it in Taplio under Settings > Integrations.")
        self._api_key = api_key
        self._session = session or requests.Session()

    def request(
        self,
        method: str,
        path: str,
        query: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Call the API and return the parsed envelope ({"data", "meta"}), or {} for 204."""
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "X-Taplio-Source": SOURCE_HEADER,
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        }
        kwargs: dict[str, Any] = {"headers": headers, "timeout": TIMEOUT_SECONDS}
        pairs = build_query(query)
        if pairs:
            kwargs["params"] = pairs
        if body is not None:
            kwargs["json"] = {k: v for k, v in body.items() if not _is_empty(v)}
        try:
            response = self._session.request(method, BASE_URL + path, **kwargs)
        except requests.Timeout as exc:
            raise TaplioError("The Taplio API did not answer in time. Try again in a moment.") from exc
        except requests.RequestException as exc:
            raise TaplioError(f"Could not reach the Taplio API: {type(exc).__name__}.") from exc

        if response.status_code >= 400:
            message, code = _error_message(response)
            raise TaplioError(message, status=response.status_code, code=code)
        if response.status_code == 204 or not response.content:
            return {}
        try:
            payload = response.json()
        except ValueError as exc:
            raise TaplioError("The Taplio API returned a response that is not JSON.") from exc
        return payload if isinstance(payload, dict) else {"data": payload}
