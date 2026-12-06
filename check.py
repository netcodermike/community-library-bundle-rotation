"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze

assert [(row["group"], row["bundle"]) for row in report["allocations"]] == [
    ("Oak", "atlas-6"), ("Willow", "birds-5"), ("Spruce", None), ("Juniper", "atlas-4"),
]
assert report["unused"] == ["spare-2"]
request = {"id": "A", "topic": "space", "requested_on": "2026-11-30", "min_books": 2, "max_books": 2}
bundle = {"id": "b", "topic": "space", "books": 2}
ties = analyze({"requests": [dict(request, id="B"), request], "bundles": [bundle, dict(bundle, id="a")]})
assert [(row["group"], row["bundle"]) for row in ties["allocations"]] == [("B", "a"), ("A", "b")]
assert analyze({"requests": [request], "bundles": []})["allocations"][0]["status"] == "waiting"
rejects({"requests": [dict(request, requested_on="2026-02-29")], "bundles": []})
rejects({"requests": [dict(request, min_books=3)], "bundles": []})
rejects({"requests": [], "bundles": [bundle, bundle]})

print("Synthetic sample and edge cases passed.")
