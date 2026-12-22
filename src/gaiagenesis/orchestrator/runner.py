"""Orchestrator entry point for adapter-based GAIAGENESIS runs."""

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any, Callable

from ..core.contracts import EvidenceStatus, ModuleStatus, NumericalStatus, RunManifest
from ..verification.conservation import verify_positivity


def _git_revision() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def _code_source_hash() -> str | None:
    revision = _git_revision() or ""
    if not revision:
        return None
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        check=False,
        capture_output=True,
        text=True,
    )
    payload = hashlib.sha256(revision.encode("utf-8"))
    if listed.returncode != 0:
        return None
    paths = sorted(set(line for line in listed.stdout.splitlines() if line))
    for relative in paths:
        path = Path(relative)
        if path.is_file() and ".venv" not in path.parts:
            payload.update(relative.encode("utf-8"))
            payload.update(b"\0")
            try:
                payload.update(path.read_bytes())
            except OSError:
                return None
            payload.update(b"\0")
        else:
            if not path.is_symlink():
                return None
    return payload.hexdigest()


def run_scenario(
    scenario: dict[str, Any],
    adapter: Callable[[dict[str, Any]], dict[str, Any]],
) -> dict[str, Any]:
    adapter_output: dict[str, Any]
    try:
        adapter_output = adapter({"params": {}, "scenario": scenario})
    except Exception as exc:
        adapter_output = {
            "params": {},
            "result": {
                "rows": [],
                "error": {"type": type(exc).__name__, "message": str(exc)},
            },
        }
    try:
        if not isinstance(adapter_output, dict):
            raise TypeError("adapter result must be an object")
        result = adapter_output.get("result")
        if not isinstance(result, dict):
            raise TypeError("adapter result.result must be an object")
    except Exception as exc:
        adapter_output = {
            "params": {},
            "result": {
                "rows": [],
                "error": {"type": type(exc).__name__, "message": str(exc)},
            },
        }
        result = adapter_output["result"]
    numerical_status = NumericalStatus.OK
    rows = result.get("rows", [])
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        rows = []
        result["error"] = {"type": "ContractError", "message": "result.rows must be a list of objects"}
    if not rows:
        numerical_status = NumericalStatus.FAILED
    for row_index, row in enumerate(rows):
        try:
            verify_positivity({
                name: float(value)
                for name, value in row.items()
                if name != "time_days"
            })
        except (TypeError, ValueError):
            numerical_status = NumericalStatus.FAILED
            break
    manifest = RunManifest(
        evidence_statuses={
            "pbr02": EvidenceStatus.NOT_ASSESSED,
            "scenario_loader": EvidenceStatus.TESTED,
            "orchestrator": EvidenceStatus.TESTED,
        },
        module_statuses={
            "pbr02": ModuleStatus.IMPLEMENTED,
            "scenario_loader": ModuleStatus.TESTED,
            "orchestrator": ModuleStatus.TESTED,
        },
        claim_statuses={
            "coupled_biological_validation": EvidenceStatus.NOT_ASSESSED,
            "algae_production_prediction": EvidenceStatus.NOT_ASSESSED,
        },
        numerical_status=numerical_status,
        code_revision=_git_revision(),
        code_source_hash=_code_source_hash(),
        configuration_hash=scenario["_configuration_hash"],
        data_ids=tuple(scenario["provenance"].get("data_ids", [])),
        provenance_source=scenario["provenance"]["source"],
        provenance_metadata={
            key: value
            for key, value in scenario["provenance"].items()
            if key not in ("source", "data_ids")
        },
        solver=dict(scenario["solver"]),
    )
    return {"manifest": manifest.to_dict(), "result": adapter_output["result"]}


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
