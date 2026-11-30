import importlib.util
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from taplio_api import tool_base
from taplio_api.client import TaplioClient, TaplioError, build_query
from taplio_api.operations import BY_KEY, OPERATIONS


class FakeResponse:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self._payload = payload
        self.content = b"" if payload is None else b"x"

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return self.response


def test_build_query_drops_empty_and_repeats_lists():
    pairs = build_query({"a": "", "b": None, "c": ["x", "", "y"], "d": 3, "e": "  "})
    assert pairs == [("c", "x"), ("c", "y"), ("d", "3")]


def test_client_sends_auth_and_source_headers():
    session = FakeSession(FakeResponse(payload={"data": [], "meta": {}}))
    TaplioClient("k", session=session).request("GET", "/posts/drafts", query={"limit": 1})
    method, url, kwargs = session.calls[0]
    assert (method, url) == ("GET", "https://api.taplio.com/v1/posts/drafts")
    assert kwargs["headers"]["Authorization"] == "Bearer k"
    assert kwargs["headers"]["X-Taplio-Source"] == "dify"
    assert kwargs["params"] == [("limit", "1")]


def test_client_error_message_does_not_leak_key():
    session = FakeSession(FakeResponse(401, {"error": {"code": "unauthorized", "message": "Invalid API key"}}))
    with pytest.raises(TaplioError) as exc:
        TaplioClient("secret-key", session=session).request("GET", "/posts/drafts")
    assert "secret-key" not in str(exc.value)
    assert exc.value.status == 401


def test_leads_filters_become_repeated_keys():
    path, query, body = tool_base.build_request(
        BY_KEY["find_leads"],
        {"industry": "Oil, Gas, and Mining; technology, information and media", "country": "france;United States", "limit": 5.0, "q": ""},
    )
    assert path == "/leads" and body is None
    assert query["industry"] == ["Oil, Gas, and Mining", "Technology, Information and Media"]
    assert query["country"] == ["France", "United States"]
    assert query["limit"] == 5 and "q" not in query


def test_leads_rejects_unknown_enum():
    with pytest.raises(TaplioError):
        tool_base.build_request(BY_KEY["find_leads"], {"department": "Growth"})


def test_analytics_dates_are_trimmed_to_ymd():
    _, query, _ = tool_base.build_request(BY_KEY["get_account_analytics"], {"from": "2026-11-01T10:00:00Z", "to": "2026-11-30"})
    assert query == {"from": "2026-11-01", "to": "2026-11-30"}


def test_path_params_are_encoded_and_required():
    path, _, _ = tool_base.build_request(BY_KEY["get_like"], {"post_urn": "urn:li:activity:1"})
    assert path == "/likes/urn%3Ali%3Aactivity%3A1"
    with pytest.raises(TaplioError):
        tool_base.build_request(BY_KEY["get_post_draft"], {"draft_id": " "})


def test_body_only_for_writes():
    _, _, body = tool_base.build_request(BY_KEY["create_post_draft"], {"content": " Hello "})
    assert body == {"content": "Hello"}
    _, _, body = tool_base.build_request(BY_KEY["delete_post_draft"], {"draft_id": "d1"})
    assert body is None


def test_shape_list_and_empty():
    out = tool_base.shape_result(BY_KEY["list_post_drafts"], {"data": [{"id": 1}], "meta": {"next_cursor": "c"}})
    assert out == {"items": [{"id": 1}], "count": 1, "next_cursor": "c"}
    assert tool_base.shape_result(BY_KEY["delete_post_draft"], {}) == {"success": True}


@pytest.mark.parametrize("op", OPERATIONS, ids=[op["key"] for op in OPERATIONS])
def test_generated_files_match_catalogue(op):
    spec = yaml.safe_load((ROOT / "tools" / f"{op['key']}.yaml").read_text(encoding="utf-8"))
    assert spec["identity"]["name"] == op["key"]
    assert [p["name"] for p in spec["parameters"]] == [p["name"] for p in op["params"]]
    module_path = ROOT / "tools" / f"{op['key']}.py"
    module_spec = importlib.util.spec_from_file_location(f"tools_{op['key']}", module_path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    subclasses = [v for v in vars(module).values() if isinstance(v, type) and issubclass(v, tool_base.Tool) and v is not tool_base.Tool]
    assert len(subclasses) == 1 and subclasses[0].operation_key == op["key"]
