"""
CseClient — minimal, read-only oneM2M CSE client for the smart home center.

Only what the tile apps need: a GET against the CSE base resource, reading
the standard HTTP "Date" response header as the CSE's current date/time, and
a generic read-only retrieve() that GETs any resource below the CSE base and
returns its JSON body.
Follows the same conventions as testlab/tools/onem2m.py (originator
"CAdmin", release version indicator "4"); requests never raise, errors are
returned as result dictionaries so tile apps can react to them.

The CSE URL is resolved per instance with this precedence: explicit
constructor argument > CSE_URL environment variable > DEFAULT_CSE_URL
fallback constant. This lets every team member point at their own local
CSE via .env without touching code — see .env.example.
"""

import json
import os
import uuid
from email.utils import parsedate_to_datetime

import httpx

DEFAULT_CSE_URL = "http://192.168.2.230:8080/cse-in"
CSE_URL_ENV_VAR = "CSE_URL"
DEFAULT_ORIGINATOR = "CAdmin"
RELEASE_VERSION = "4"
DEFAULT_TIMEOUT = 5.0


class CseClient:
    """Thin, read-only HTTP client for the oneM2M CSE base resource."""

    def __init__(
        self,
        cse_url: str | None = None,
        originator: str = DEFAULT_ORIGINATOR,
        transport: httpx.BaseTransport | None = None,
    ):
        resolved_url = cse_url or os.environ.get(CSE_URL_ENV_VAR, DEFAULT_CSE_URL)
        self.cse_url = resolved_url.rstrip("/")
        self.originator = originator
        self._client = httpx.Client(transport=transport, timeout=DEFAULT_TIMEOUT)

    def get_date_time(self) -> dict:
        """Return the CSE's current date/time, read from the HTTP Date header."""
        headers = {
            "Accept": "application/json",
            "X-M2M-Origin": self.originator,
            "X-M2M-RI": str(uuid.uuid4()),
            "X-M2M-RVI": RELEASE_VERSION,
        }
        try:
            response = self._client.get(self.cse_url, headers=headers)
        except httpx.HTTPError as exc:
            return {"success": False, "error": str(exc)}

        # The CSE sends a Date header even on error responses — never show
        # an error response as a valid time.
        if not response.is_success:
            return {"success": False, "error": f"CSE responded with HTTP {response.status_code}."}

        date_header = response.headers.get("Date")
        if not date_header:
            return {"success": False, "error": "CSE response had no Date header."}

        try:
            when = parsedate_to_datetime(date_header)
        except ValueError:
            return {"success": False, "error": f"CSE sent an unparsable Date header: {date_header!r}"}
        return {"success": True, "date_time": when.strftime("%Y-%m-%d %H:%M:%S %Z")}

    def retrieve(self, path: str, originator: str | None = None) -> dict:
        """GET a resource relative to the CSE base (e.g. "CShelly/power/la").

        Never raises. Returns one of:
          {"success": True, "status": int, "body": dict}
          {"success": False, "kind": "not_found",   "status": 404, "error": str}
          {"success": False, "kind": "unreachable", "status": int | None, "error": str}  # transport error or 5xx
          {"success": False, "kind": "http_error",  "status": int, "error": str}         # other non-2xx
          {"success": False, "kind": "parse_error", "status": int, "error": str}         # 2xx, body not a JSON object
        """
        url = f"{self.cse_url}/{path.lstrip('/')}"
        headers = {
            "Accept": "application/json",
            "X-M2M-Origin": originator or self.originator,
            "X-M2M-RI": str(uuid.uuid4()),
            "X-M2M-RVI": RELEASE_VERSION,
        }
        try:
            response = self._client.get(url, headers=headers)
        except httpx.HTTPError as exc:
            return {"success": False, "kind": "unreachable", "status": None, "error": str(exc)}

        status = response.status_code
        if status == 404:
            return {"success": False, "kind": "not_found", "status": status, "error": "Resource not found."}
        if status >= 500:
            return {
                "success": False,
                "kind": "unreachable",
                "status": status,
                "error": f"CSE responded with HTTP {status}.",
            }
        if not response.is_success:
            return {
                "success": False,
                "kind": "http_error",
                "status": status,
                "error": f"CSE responded with HTTP {status}.",
            }

        try:
            body = json.loads(response.text)
        except ValueError:
            body = None
        if not isinstance(body, dict):
            return {
                "success": False,
                "kind": "parse_error",
                "status": status,
                "error": "CSE response body is not a JSON object.",
            }
        return {"success": True, "status": status, "body": body}
