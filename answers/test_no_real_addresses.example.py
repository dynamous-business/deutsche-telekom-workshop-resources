"""Review policy rule, checked by script: no test calls a real hub or device address.

Two ways a test reaches a real hub: it names a real address, or it builds a
CseClient without a fake transport and falls through to CSE_URL / the default.
"""
import ast
import re
from pathlib import Path

TESTS_DIR = Path(__file__).parent
# Reserved names (RFC 2606) can never resolve to a real hub. Loopback can: it is the local ACME CSE.
FAKE_HOST = re.compile(r"(\.test|\.example|\.invalid)$|^(example\.(com|org|net))$")
URL = re.compile(r"[a-z][a-z0-9+.-]*://([^/:\s\"']+)", re.IGNORECASE)
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def _test_files():
    return [p for p in TESTS_DIR.glob("*.py") if p.name != Path(__file__).name]


def test_no_real_address_literal_in_tests():
    bad = []
    for path in _test_files():
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            hosts = {h for h in URL.findall(line) if not FAKE_HOST.search(h.lower())}
            hosts |= set(IPV4.findall(line))
            bad += [f"{path.name}:{n}: {h}" for h in sorted(hosts)]
    assert not bad, "tests name a real hub or device address:\n" + "\n".join(bad)


def test_every_cse_client_in_tests_has_a_fake_transport():
    bad = []
    for path in _test_files():
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name == "CseClient" and not any(k.arg == "transport" for k in node.keywords):
                bad.append(f"{path.name}:{node.lineno}")
    assert not bad, "CseClient built without transport= (would call CSE_URL or the default hub):\n" + "\n".join(bad)
