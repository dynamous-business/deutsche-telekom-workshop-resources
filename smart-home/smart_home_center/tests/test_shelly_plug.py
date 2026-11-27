"""Unit tests for ShellyPlugApp.fetch(), driven by a fake CSE on httpx.MockTransport (no sockets)."""

import json

import httpx
import pytest

from smart_home_center.apps.base import TileData
from smart_home_center.apps.cse_clock import CseClockApp
from smart_home_center.apps.shelly_plug import ShellyPlugApp
from smart_home_center.cse_client import CseClient

DASH = "—"
TITLE = "Shelly Plug S"
AE_PATH = "/cse-in/CShelly"
POWER = "/cse-in/CShelly/power/la"
ENERGY = "/cse-in/CShelly/energy/la"
STATE = "/cse-in/CShelly/state/la"
AE_BODY = json.dumps({"m2m:ae": {"rn": "CShelly", "aei": "CTEST123"}})
NOT_FOUND = (404, json.dumps({"m2m:dbg": "resource not found"}))


def cin(con) -> str:
    return json.dumps({"m2m:cin": {"cnf": "text/plain:0", "con": con}})


class FakeCse:
    """Routes keyed by URL path -> (status, body_str) or an exception instance to raise."""

    def __init__(self, routes: dict):
        self.routes = routes
        self.requests: list[tuple[str, str]] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        self.requests.append((path, request.headers.get("X-M2M-Origin")))
        route = self.routes.get(path, NOT_FOUND)
        if isinstance(route, Exception):
            if isinstance(route, httpx.RequestError):
                raise type(route)(str(route), request=request)
            raise route
        status, body = route
        return httpx.Response(status, text=body)

    def paths(self) -> list[str]:
        return [p for p, _ in self.requests]

    def la_paths(self) -> list[str]:
        return [p for p in self.paths() if p.endswith("/la")]


def happy_routes(power="12.34", energy="89329.211", state="true") -> dict:
    return {
        AE_PATH: (200, AE_BODY),
        POWER: (200, cin(power)),
        ENERGY: (200, cin(energy)),
        STATE: (200, cin(state)),
    }


def make_app(routes: dict) -> tuple[ShellyPlugApp, FakeCse]:
    fake = FakeCse(routes)
    client = CseClient(cse_url="http://cse.test/cse-in", transport=httpx.MockTransport(fake.handler))
    return ShellyPlugApp(client=client), fake


def error_tile(message: str) -> TileData:
    return TileData(TITLE, DASH, message)


# 1
def test_happy_path():
    app, _ = make_app(happy_routes())
    assert app.fetch() == TileData(TITLE, "12.3W | 89.329kWh | ON", None)


# 2
def test_off_and_zero():
    app, _ = make_app(happy_routes("0.0", "89400", "false"))
    assert app.fetch() == TileData(TITLE, "0.0W | 89.400kWh | OFF", None)


# 3
@pytest.mark.parametrize("state, shown", [(" True ", "ON"), ("FALSE", "OFF")])
def test_state_case_and_whitespace(state, shown):
    app, _ = make_app(happy_routes(state=state))
    assert app.fetch() == TileData(TITLE, f"12.3W | 89.329kWh | {shown}", None)


# 4
@pytest.mark.parametrize(
    "missing, expected",
    [
        (POWER, f"{DASH} | 89.329kWh | ON"),
        (ENERGY, f"12.3W | {DASH} | ON"),
        (STATE, f"12.3W | 89.329kWh | {DASH}"),
    ],
)
def test_one_metric_not_found(missing, expected):
    routes = happy_routes()
    routes[missing] = NOT_FOUND
    app, _ = make_app(routes)
    assert app.fetch() == TileData(TITLE, expected, None)


# 5
def test_all_metrics_not_found():
    app, _ = make_app({AE_PATH: (200, AE_BODY)})
    assert app.fetch() == TileData(TITLE, f"{DASH} | {DASH} | {DASH}", None)


# 6
def test_ae_not_registered_means_no_data_yet():
    app, fake = make_app({AE_PATH: NOT_FOUND})
    assert app.fetch() == TileData(TITLE, f"{DASH} | {DASH} | {DASH}", None)
    assert fake.la_paths() == []


# 7
def test_transport_error_on_lookup():
    app, _ = make_app({AE_PATH: httpx.ConnectError("refused")})
    assert app.fetch() == error_tile("CSE Unreachable")


# 8
def test_server_error_mid_read_short_circuits():
    routes = happy_routes()
    routes[ENERGY] = (500, "")
    app, fake = make_app(routes)
    assert app.fetch() == error_tile("CSE Unreachable")
    assert STATE not in fake.paths()


# 9
def test_connect_error_on_power():
    routes = happy_routes()
    routes[POWER] = httpx.ConnectError("refused")
    app, fake = make_app(routes)
    assert app.fetch() == error_tile("CSE Unreachable")
    assert fake.la_paths() == [POWER]


# 10
def test_malformed_json():
    routes = happy_routes()
    routes[POWER] = (200, "{not json")
    app, _ = make_app(routes)
    assert app.fetch() == error_tile("Parse Error")


# 11
@pytest.mark.parametrize(
    "body",
    [
        "{}",
        json.dumps({"m2m:cin": {"cnf": "text/plain:0"}}),
        json.dumps({"m2m:cin": {"con": 12}}),
        json.dumps({"m2m:cin": "oops"}),
    ],
)
def test_missing_or_wrong_type_con(body):
    routes = happy_routes()
    routes[POWER] = (200, body)
    app, _ = make_app(routes)
    assert app.fetch() == error_tile("Parse Error")


# 12
@pytest.mark.parametrize(
    "path, con",
    [(POWER, "abc"), (POWER, "nan"), (ENERGY, "inf"), (STATE, "on"), (STATE, "1")],
)
def test_invalid_values(path, con):
    routes = happy_routes()
    routes[path] = (200, cin(con))
    app, _ = make_app(routes)
    assert app.fetch() == error_tile("Parse Error")


# 13
def test_html_in_con_never_reaches_tile():
    routes = happy_routes(power="<img src=x onerror=alert(1)>")
    app, _ = make_app(routes)
    tile = app.fetch()
    assert tile == error_tile("Parse Error")
    assert "<" not in tile.value
    assert "<" not in tile.error


# 14
def test_forbidden_clears_cached_aei():
    routes = happy_routes()
    routes[POWER] = (403, json.dumps({"m2m:dbg": "no privilege"}))
    app, fake = make_app(routes)
    assert app.fetch() == error_tile("CSE Error (HTTP 403)")
    assert app.fetch() == error_tile("CSE Error (HTTP 403)")
    assert fake.paths().count(AE_PATH) == 2


# 15
def test_aei_is_cached():
    app, fake = make_app(happy_routes())
    app.fetch()
    app.fetch()
    assert fake.paths().count(AE_PATH) == 1


# 16
def test_originators():
    app, fake = make_app(happy_routes())
    app.fetch()
    assert fake.requests[0] == (AE_PATH, "C")
    la_origins = {origin for path, origin in fake.requests if path.endswith("/la")}
    assert la_origins == {"CTEST123"}


# 17
@pytest.mark.parametrize(
    "body",
    [json.dumps({"m2m:ae": {"rn": "CShelly"}}), json.dumps({"m2m:cb": {"rn": "cse-in"}})],
)
def test_lookup_without_aei(body):
    routes = happy_routes()
    routes[AE_PATH] = (200, body)
    app, _ = make_app(routes)
    assert app.fetch() == error_tile("Parse Error")


# 18
@pytest.mark.parametrize("path", [AE_PATH, POWER])
def test_never_raises_on_non_httpx_exception(path):
    routes = happy_routes()
    routes[path] = RuntimeError("boom")
    app, _ = make_app(routes)
    assert app.fetch() == TileData(TITLE, DASH, "CSE Unreachable")


# 19
def test_registry():
    from smart_home_center.apps import APPS

    assert isinstance(APPS[0], CseClockApp)
    assert sum(isinstance(a, ShellyPlugApp) for a in APPS) == 1
    slugs = [a.slug for a in APPS]
    assert len(slugs) == len(set(slugs))
