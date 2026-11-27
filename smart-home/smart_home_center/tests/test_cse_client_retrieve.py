"""Unit tests for CseClient.retrieve(), driven by httpx.MockTransport (no sockets, no CSE)."""

import json

import httpx
import pytest

from smart_home_center.cse_client import CseClient

BASE = "http://cse.test/cse-in"


def make_client(handler) -> CseClient:
    return CseClient(cse_url=BASE, transport=httpx.MockTransport(handler))


def respond(status: int, text: str = ""):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, text=text)

    return handler


def test_success_returns_body():
    body = {"m2m:cin": {"con": "1"}}
    r = make_client(respond(200, json.dumps(body))).retrieve("CShelly/power/la")
    assert r == {"success": True, "status": 200, "body": body}


@pytest.mark.parametrize("path", ["CShelly/power/la", "/CShelly/power/la"])
def test_request_shape_with_originator(path):
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="{}")

    make_client(handler).retrieve(path, originator="CTEST123")
    (req,) = seen
    assert str(req.url) == f"{BASE}/CShelly/power/la"
    assert req.method == "GET"
    assert req.headers["X-M2M-RVI"] == "4"
    assert req.headers["Accept"] == "application/json"
    assert req.headers["X-M2M-RI"]
    assert req.headers["X-M2M-Origin"] == "CTEST123"


def test_default_originator_is_cadmin():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="{}")

    make_client(handler).retrieve("CShelly")
    assert seen[0].headers["X-M2M-Origin"] == "CAdmin"


def test_not_found():
    r = make_client(respond(404, '{"m2m:dbg": "resource not found"}')).retrieve("CShelly/x/la")
    assert r["success"] is False
    assert r["kind"] == "not_found"
    assert r["status"] == 404


@pytest.mark.parametrize("status", [500, 503])
def test_server_error_is_unreachable(status):
    r = make_client(respond(status)).retrieve("CShelly")
    assert r["success"] is False
    assert r["kind"] == "unreachable"
    assert r["status"] == status


def test_transport_error_is_unreachable():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    r = make_client(handler).retrieve("CShelly")
    assert r["success"] is False
    assert r["kind"] == "unreachable"
    assert r["status"] is None


def test_other_non_2xx_is_http_error():
    r = make_client(respond(403)).retrieve("CShelly")
    assert r["success"] is False
    assert r["kind"] == "http_error"
    assert r["status"] == 403


@pytest.mark.parametrize("text", ["not json", "[1, 2]"])
def test_body_not_a_json_object_is_parse_error(text):
    r = make_client(respond(200, text)).retrieve("CShelly")
    assert r["success"] is False
    assert r["kind"] == "parse_error"
    assert r["status"] == 200
