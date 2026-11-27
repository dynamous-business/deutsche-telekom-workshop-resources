"""ShellyPlugApp: dashboard tile for the Shelly Plug S (spec section 4).

Reads the latest content instance of CShelly/{power,energy,state} (written by the
Shelly IPE) and renders "{power}W | {energy}kWh | {state}". Read-only; refresh is
driven by the dashboard's global poll.

Only formatted numbers, ON/OFF, the placeholder and fixed error strings ever reach
TileData: the dashboard renders tiles through innerHTML, so raw CSE text must not.
"""

import math

from smart_home_center.apps.base import TileData
from smart_home_center.cse_client import CseClient

AE_NAME = "CShelly"
LOOKUP_ORIGINATOR = "C"  # spec 2.1 AE lookup
PLACEHOLDER = "—"
CSE_UNREACHABLE = "CSE Unreachable"
PARSE_ERROR = "Parse Error"


def _parse_finite(con: str) -> float | None:
    try:
        value = float(con.strip())
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _fmt_power(con: str) -> str | None:
    value = _parse_finite(con)
    return None if value is None else f"{value:.1f}"


def _fmt_energy(con: str) -> str | None:
    # The IPE stores the plug's raw aenergy.total in Wh; show kWh.
    value = _parse_finite(con)
    return None if value is None else f"{value / 1000:.3f}"


def _fmt_state(con: str) -> str | None:
    return {"true": "ON", "false": "OFF"}.get(con.strip().lower())


class ShellyPlugApp:
    slug = "shelly-plug-s"
    title = "Shelly Plug S"

    def __init__(self, client: CseClient | None = None):
        self._client = client or CseClient()
        self._aei: str | None = None

    def fetch(self) -> TileData:
        try:
            return self._fetch()
        except Exception:
            # Last-resort guard: fetch() must never raise. retrieve() only catches
            # httpx errors; any other exception in practice comes from the transport.
            return self._error(CSE_UNREACHABLE)

    def _error(self, message: str) -> TileData:
        return TileData(title=self.title, value=PLACEHOLDER, error=message)

    def _failure(self, result: dict) -> TileData:
        """Map a failed retrieve() (other than not_found) to a tile-level error."""
        kind = result["kind"]
        if kind == "unreachable":
            return self._error(CSE_UNREACHABLE)
        if kind == "parse_error":
            return self._error(PARSE_ERROR)
        return self._error(f"CSE Error (HTTP {result['status']})")

    def _fetch(self) -> TileData:
        if self._aei is None:
            r = self._client.retrieve(AE_NAME, originator=LOOKUP_ORIGINATOR)
            if not r["success"]:
                if r["kind"] == "not_found":
                    # AE not registered yet: the IPE has not run, so no data yet.
                    return TileData(title=self.title, value=" | ".join([PLACEHOLDER] * 3))
                return self._failure(r)
            ae = r["body"].get("m2m:ae")
            aei = ae.get("aei") if isinstance(ae, dict) else None
            if not isinstance(aei, str) or not aei:
                return self._error(PARSE_ERROR)
            self._aei = aei

        readings: dict[str, str | None] = {}
        for container, formatter in (("power", _fmt_power), ("energy", _fmt_energy), ("state", _fmt_state)):
            r = self._client.retrieve(f"{AE_NAME}/{container}/la", originator=self._aei)
            if not r["success"]:
                if r["kind"] == "not_found":
                    readings[container] = None
                    continue
                if r["kind"] == "http_error" and r["status"] == 403:
                    self._aei = None
                return self._failure(r)
            cin = r["body"].get("m2m:cin")
            con = cin.get("con") if isinstance(cin, dict) else None
            if not isinstance(con, str):
                return self._error(PARSE_ERROR)
            formatted = formatter(con)
            if formatted is None:
                return self._error(PARSE_ERROR)
            readings[container] = formatted

        power = readings["power"]
        energy = readings["energy"]
        state = readings["state"]
        power_s = f"{power}W" if power is not None else PLACEHOLDER
        energy_s = f"{energy}kWh" if energy is not None else PLACEHOLDER
        state_s = state if state is not None else PLACEHOLDER
        return TileData(title=self.title, value=f"{power_s} | {energy_s} | {state_s}")
