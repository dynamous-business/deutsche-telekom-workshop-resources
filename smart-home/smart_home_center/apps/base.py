"""
TileApp — the interface every application implements to appear as a tile in
the smart home center.

A tile app exposes a stable `slug`, a display `title`, and a `fetch()`
method returning the data to render on its tile. `fetch()` must never
raise — failures are reported through `TileData.error` so the UI can show
a degraded tile instead of crashing the whole dashboard.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class TileData:
    title: str
    value: str
    error: str | None = None


class TileApp(Protocol):
    slug: str
    title: str

    def fetch(self) -> TileData: ...
