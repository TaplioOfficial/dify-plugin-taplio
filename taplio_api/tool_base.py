"""Shared runtime for every Taplio tool: turns Dify parameters into one API call.

Each file in tools/ subclasses TaplioTool through the module attribute
(`tool_base.TaplioTool`) so that the module only exposes its own Tool subclass,
which is what the Dify plugin loader expects.
"""

from __future__ import annotations

import re
from collections.abc import Generator
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from taplio_api.client import TaplioClient, TaplioError
from taplio_api.operations import BY_KEY, COUNTRIES

_YMD = re.compile(r"^\d{4}-\d{2}-\d{2}")
_COUNTRY_BY_LOWER = {c.lower(): c for c in COUNTRIES}


def _blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def split_list(value: Any) -> list[str]:
    """Values separated by semicolons or new lines (commas are part of some allowed values)."""
    if isinstance(value, (list, tuple)):
        items = [str(v) for v in value]
    else:
        items = re.split(r"[;\n]", str(value))
    return [item.strip() for item in items if item and item.strip()]


def to_int(name: str, value: Any) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise TaplioError(f"{name} must be a number.") from exc
    if number != int(number):
        raise TaplioError(f"{name} must be a whole number.")
    return int(number)


def to_ymd(name: str, value: Any) -> str:
    """Analytics dates must be YYYY-MM-DD: keep the date part of any ISO value."""
    text = str(value).strip()
    if _YMD.match(text):
        return text[:10]
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise TaplioError(f"{name} must be a date such as 2026-11-30.") from exc
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(UTC)
    return parsed.strftime("%Y-%m-%d")


def to_enum_list(name: str, value: Any, allowed: list[str]) -> list[str]:
    by_lower = {a.lower(): a for a in allowed}
    result = []
    for item in split_list(value):
        match = by_lower.get(item.lower())
        if match is None:
            raise TaplioError(f"{name}: '{item}' is not an allowed value. Use one or more of: {'; '.join(allowed)}.")
        result.append(match)
    return result


def to_country_list(value: Any) -> list[str]:
    result = []
    for item in split_list(value):
        match = _COUNTRY_BY_LOWER.get(item.lower())
        if match is None:
            raise TaplioError(f"Countries: '{item}' is not a known country name. Use the English name, such as France or United States.")
        result.append(match)
    return result


def convert(param: dict[str, Any], value: Any) -> Any:
    kind = param.get("convert")
    label = param["label"]
    if kind == "int":
        return to_int(label, value)
    if kind == "ymd":
        return to_ymd(label, value)
    if kind == "list":
        return split_list(value)
    if kind == "enum_list":
        return to_enum_list(label, value, param["enum"])
    if kind == "country_list":
        return to_country_list(value)
    if kind == "csv":
        return ",".join(part.strip() for part in str(value).split(",") if part.strip())
    if isinstance(value, str):
        return value.strip()
    return value


def build_request(operation: dict[str, Any], parameters: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, Any] | None]:
    """Return (path, query, body) for an operation and the Dify tool parameters."""
    path = operation["path"]
    query: dict[str, Any] = {}
    body: dict[str, Any] = {}
    for param in operation["params"]:
        name = param["name"]
        value = parameters.get(name)
        if _blank(value) or (isinstance(value, (list, tuple)) and not value):
            if param.get("required"):
                raise TaplioError(f"{param['label']} is required.")
            continue
        value = convert(param, value)
        if param["where"] == "path":
            path = path.replace("{" + name + "}", quote(str(value), safe=""))
        elif param["where"] == "query":
            query[name] = value
        else:
            body[name] = value
    has_body = operation["method"] in ("POST", "PATCH", "PUT")
    return path, query, (body if has_body else None)


def shape_result(operation: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    if operation["response"] == "empty":
        return {"success": True}
    data = payload.get("data")
    if operation["response"] == "list":
        meta = payload.get("meta") or {}
        items = data if isinstance(data, list) else ([] if data is None else [data])
        return {"items": items, "count": len(items), "next_cursor": meta.get("next_cursor")}
    if isinstance(data, dict):
        return data
    return {"result": data}


class TaplioToolError(Exception):
    """Raised from a tool so Dify shows the Taplio error message to the user or the agent."""


class TaplioTool(Tool):
    operation_key: str = ""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        operation = BY_KEY[self.operation_key]
        try:
            client = TaplioClient(self.runtime.credentials.get("api_key", ""))
            path, query, body = build_request(operation, tool_parameters)
            payload = client.request(operation["method"], path, query=query, body=body)
        except TaplioError as exc:
            raise TaplioToolError(str(exc)) from None
        yield self.create_json_message(shape_result(operation, payload))
