"""Canonical JSON receipt writer."""

import hashlib
import json
from pathlib import Path
from typing import Any


def write_receipt(run: dict[str, Any], destination: str | Path) -> Path:
    output = Path(destination)
    output.parent.mkdir(parents=True, exist_ok=True)
    canonical = json.dumps(run, sort_keys=True, separators=(",", ":")).encode("utf-8")
    receipt = {
        "receipt_sha256": hashlib.sha256(canonical).hexdigest(),
        "run": run,
    }
    output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return output
