"""
Tile app registry.

Every application that should appear as a tile in the smart home center is
registered here. Add new applications to this list — no auto-discovery
magic, just a plain list of TileApp instances.
"""

from .cse_clock import CseClockApp
from .shelly_plug import ShellyPlugApp

APPS = [
    CseClockApp(),
    ShellyPlugApp(),
]
