"""JSON scenario loading and common boundary validation."""

import hashlib
import json
import math
from pathlib import Path
from typing import Any


REQUIRED_KEYS = (
    "scenario", "geometry", "external_medium", "external_temperature_c",
    "pressure_kpa", "irradiance", "light_schedule", "humidity", "flow",
    "energy", "initial_state", "duration_days", "solver",
    "organism_profile", "maintenance", "provenance",
)


def _parse_yaml_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return None
    if value.lower() in ("true", "false"):
        return value.lower() == "true"
    if value.lower() in ("null", "~"):
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        pass
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value.strip("'\"")


def _parse_yaml(text: str) -> dict[str, Any]:
    """Parse the small mapping subset used by GAIAGENESIS YAML configs."""
    lines = [
        (len(line) - len(line.lstrip(" ")), line.strip())
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not lines:
        return {}

    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any]]] = [(-1, root)]
    for indent, line in lines:
        if ":" not in line:
            raise ValueError("unsupported YAML syntax; use mappings or JSON-compatible YAML")
        key, raw = line.split(":", 1)
        key = key.strip()
        raw = raw.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if not stack:
            raise ValueError("invalid YAML indentation")
        parent = stack[-1][1]
        if raw:
            try:
                inline = json.loads(raw) if raw.startswith(("{", "[")) else _parse_yaml_scalar(raw)
            except json.JSONDecodeError:
                inline = _parse_yaml_scalar(raw)
            parent[key] = inline
        else:
            child: dict[str, Any] = {}
            parent[key] = child
            stack.append((indent, child))
    return root


def load_scenario(path: str | Path) -> dict[str, Any]:
    scenario_path = Path(path)
    text = scenario_path.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        if scenario_path.suffix.lower() not in (".yaml", ".yml"):
            raise
        try:
            data = _parse_yaml(text)
        except ValueError as yaml_exc:
            raise ValueError(f"could not parse YAML scenario {scenario_path}: {yaml_exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("scenario root must be a JSON object")
    if not isinstance(data.get("scenario"), str) or not data["scenario"].strip():
        raise ValueError("scenario must be a non-empty string")
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise ValueError("missing required scenario keys: " + ", ".join(missing))
    duration = data["duration_days"]
    if isinstance(duration, bool) or not isinstance(duration, (int, float)):
        raise ValueError("duration_days must be a number")
    if not math.isfinite(float(duration)) or duration <= 0:
        raise ValueError("duration_days must be > 0")
    if not isinstance(data["light_schedule"], dict):
        raise ValueError("light_schedule must be an object")
    light = data["light_schedule"]
    if not isinstance(light.get("day_hours"), (int, float)) or isinstance(light.get("day_hours"), bool):
        raise ValueError("light_schedule.day_hours must be a number")
    if not isinstance(light.get("photoperiod_hours"), (int, float)) or isinstance(light.get("photoperiod_hours"), bool):
        raise ValueError("light_schedule.photoperiod_hours must be a number")
    if not 0 < float(light["day_hours"]) or not 0 <= float(light["photoperiod_hours"]) <= float(light["day_hours"]):
        raise ValueError("light schedule values must be physically bounded")
    pressure = data["pressure_kpa"]
    if isinstance(pressure, bool) or not isinstance(pressure, (int, float)):
        raise ValueError("pressure_kpa must be a number")
    if not math.isfinite(float(pressure)) or pressure <= 0:
        raise ValueError("pressure_kpa must be finite and > 0")
    if not isinstance(data["irradiance"], dict):
        raise ValueError("irradiance must be an object")
    irradiance = data["irradiance"].get("value")
    if isinstance(irradiance, bool) or not isinstance(irradiance, (int, float)):
        raise ValueError("irradiance.value must be a number")
    if not math.isfinite(float(irradiance)) or irradiance < 0:
        raise ValueError("irradiance.value must be finite and >= 0")
    if not isinstance(data["initial_state"], dict):
        raise ValueError("initial_state must be an object")
    required_initial = (
        "biomass_gDW_L", "dic_mmolC_L", "oxygen_mmol_L",
        "nitrogen_mmol_L", "phosphorus_mmol_L",
    )
    for name in required_initial:
        value = data["initial_state"].get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"initial_state.{name} must be a number")
        if not math.isfinite(float(value)) or value < 0:
            raise ValueError(f"initial_state.{name} must be finite and >= 0")
    temperature = data["external_temperature_c"]
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise ValueError("external_temperature_c must be a number")
    if not math.isfinite(float(temperature)):
        raise ValueError("external_temperature_c must be finite")
    solver = data["solver"]
    if not isinstance(solver, dict):
        raise ValueError("solver must be an object")
    if solver.get("method") not in ("RK45", "RK23", "DOP853", "Radau", "BDF", "LSODA"):
        raise ValueError("unsupported or missing solver.method")
    for name in ("rtol", "atol"):
        value = solver.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"solver.{name} must be a number")
        if not math.isfinite(float(value)) or value <= 0:
            raise ValueError(f"solver.{name} must be finite and > 0")
    points = solver.get("points")
    if isinstance(points, bool) or not isinstance(points, int) or points < 2:
        raise ValueError("solver.points must be an integer >= 2")
    provenance = data["provenance"]
    if not isinstance(provenance, dict):
        raise ValueError("provenance must be an object")
    if not isinstance(provenance.get("source"), str) or not provenance["source"].strip():
        raise ValueError("provenance.source is required; missing provenance fails closed")
    data_ids = provenance.get("data_ids", [])
    if not isinstance(data_ids, list) or any(not isinstance(item, str) for item in data_ids):
        raise ValueError("provenance.data_ids must be a list of strings")
    data["_configuration_hash"] = hashlib.sha256(scenario_path.read_bytes()).hexdigest()
    data["_configuration_path"] = str(scenario_path)
    return data
