#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""PreToolUse guard: tests must never name a real device or hub address.

Blocks Edit / Write / MultiEdit / NotebookEdit when the text being written into a
test file contains an IP address literal. Loopback counts: 127.0.0.1 is the local
ACME CSE. Tests use a reserved hostname (e.g. http://cse.test/cse-in) and
httpx.MockTransport instead.

Fails open: any unexpected error exits 0. The only deliberate block is exit 2.
"""

import ipaddress
import json
import re
import sys
from pathlib import PurePath

# What counts as a test file. Edit these two lines to widen or narrow the guard.
TEST_DIR_NAMES = {"tests", "test"}
TEST_FILE_PATTERN = re.compile(r"^(test_.*\.py|.*_test\.py|conftest\.py)$")

IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
IPV6_IN_URL = re.compile(r"://\[([0-9A-Fa-f:.]+)\]")


def is_test_file(path: str) -> bool:
    p = PurePath(path.replace("\\", "/"))
    if any(part.lower() in TEST_DIR_NAMES for part in p.parts[:-1]):
        return True
    return bool(TEST_FILE_PATTERN.match(p.name))


def written_text(tool_name: str, tool_input: dict) -> tuple[str, str]:
    """Return (file path, text being written) for the editing tools."""
    if tool_name == "Write":
        return tool_input.get("file_path", ""), tool_input.get("content", "")
    if tool_name == "Edit":
        return tool_input.get("file_path", ""), tool_input.get("new_string", "")
    if tool_name == "MultiEdit":
        edits = tool_input.get("edits") or []
        return tool_input.get("file_path", ""), "\n".join(e.get("new_string", "") for e in edits)
    if tool_name == "NotebookEdit":
        return tool_input.get("notebook_path", ""), tool_input.get("new_source", "")
    return "", ""


def find_addresses(text: str) -> list[str]:
    found = []
    for candidate in IPV4.findall(text):
        try:
            ipaddress.IPv4Address(candidate)
        except ValueError:
            continue  # e.g. 999.1.2.3 or a version string, not an address
        found.append(candidate)
    for candidate in IPV6_IN_URL.findall(text):
        try:
            ipaddress.IPv6Address(candidate)
        except ValueError:
            continue
        found.append(candidate)
    return sorted(set(found))


def main() -> None:
    event = json.load(sys.stdin)
    path, text = written_text(event.get("tool_name", ""), event.get("tool_input") or {})
    if not path or not text or not is_test_file(path):
        sys.exit(0)
    addresses = find_addresses(text)
    if not addresses:
        sys.exit(0)
    print(
        f"Blocked: this edit writes a real IP address into a test file ({path}): "
        f"{', '.join(addresses)}. Tests must never call a real device or hub, and loopback "
        "is the local ACME CSE. Use a reserved hostname such as http://cse.test/cse-in with "
        "httpx.MockTransport (see the FakeCse pattern in smart_home_center/tests/test_shelly_plug.py).",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)  # fail open: a broken hook must never brick the session
