"""
Smart Home Center — FastAPI backend serving the tile grid web UI.

    GET /api/tiles  -> fresh data for every registered app (apps.APPS).
    GET /            -> the static web UI (web/index.html and assets).

Reads CSE_URL (and any other future settings) from the shared .env file in
the smart_home/ directory before importing the apps — each team member can
point at their own local CSE there without touching code.

Start:  python -m smart_home_center.server
"""

import dataclasses
import os
from pathlib import Path

from dotenv import load_dotenv

# Must run before importing apps below — CseClockApp() reads CSE_URL from
# the environment at import time via apps/__init__.py's APPS registry.
load_dotenv(Path(__file__).parent.parent / ".env")

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from smart_home_center.apps import APPS

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = 8092

WEB_DIR = Path(__file__).parent / "web"

app = FastAPI(title="Smart Home Center")


@app.get("/api/tiles")
def get_tiles() -> list[dict]:
    return [dataclasses.asdict(tile_app.fetch()) for tile_app in APPS]


app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
