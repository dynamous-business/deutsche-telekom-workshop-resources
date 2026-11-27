"""
CseClockApp — dummy tile app showing the date/time obtained from the local
oneM2M CSE.

First (placeholder) application in the smart home center: it proves the
tile pipeline end to end (CSE -> app -> API -> UI) before any real device
integrations exist.
"""

from smart_home_center.apps.base import TileData
from smart_home_center.cse_client import CseClient


class CseClockApp:
    slug = "cse-clock"
    title = "CSE Date & Time"

    def __init__(self, client: CseClient | None = None):
        self._client = client or CseClient()

    def fetch(self) -> TileData:
        result = self._client.get_date_time()
        if not result["success"]:
            return TileData(title=self.title, value="—", error=result["error"])
        return TileData(title=self.title, value=result["date_time"])
