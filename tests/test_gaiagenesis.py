"""Tests for the GAIAGENESIS orchestration scaffold."""

import json
from pathlib import Path

import pytest

from gaiagenesis.adapters.pbr02 import run as run_pbr02_adapter
from gaiagenesis.orchestrator.runner import run_scenario, write_receipt
from gaiagenesis.scenarios.loader import load_scenario


@pytest.mark.parametrize("name", ["underwater", "desert"])
def test_principal_scenarios_load_and_run(name):
    scenario = load_scenario(Path("configs") / f"{name}.json")
    run = run_scenario(scenario, run_pbr02_adapter)

    manifest = run["manifest"]
    assert manifest["execution_profile"] == "ARCH_EXPLORE"
    assert manifest["numerical_status"] == "OK"
    assert manifest["configuration_hash"]
    assert manifest["claim_statuses"]["algae_production_prediction"] == "NOT_ASSESSED"
    assert run["result"]["row_count"] == 501


def test_scenario_loader_rejects_missing_keys(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps({"scenario": "invalid"}), encoding="utf-8")
    with pytest.raises(ValueError, match="missing required scenario keys"):
        load_scenario(path)


def test_scenario_loader_rejects_nonpositive_duration(tmp_path):
    source = json.loads(Path("configs/underwater.json").read_text(encoding="utf-8"))
    source["duration_days"] = 0
    path = tmp_path / "invalid-duration.json"
    path.write_text(json.dumps(source), encoding="utf-8")
    with pytest.raises(ValueError, match="duration_days"):
        load_scenario(path)


def test_receipt_is_written_with_hash(tmp_path):
    scenario = load_scenario("configs/underwater.json")
    run = run_scenario(scenario, run_pbr02_adapter)
    path = write_receipt(run, tmp_path / "receipt.json")
    receipt = json.loads(path.read_text(encoding="utf-8"))
    assert len(receipt["receipt_sha256"]) == 64
    assert receipt["run"]["manifest"]["execution_profile"] == "ARCH_EXPLORE"


def test_numeric_output_with_negative_inventory_fails_status(tmp_path):
    scenario = load_scenario("configs/underwater.json")

    def negative_adapter(_payload):
        return {
            "params": {},
            "result": {"rows": [{"time_days": 0.0, "oxygen_mmol_L": -1.0}]},
        }

    run = run_scenario(scenario, negative_adapter)
    assert run["manifest"]["numerical_status"] == "FAILED"


def test_adapter_exception_is_reported_as_failed_numerics():
    scenario = load_scenario("configs/underwater.json")

    def failing_adapter(_payload):
        raise RuntimeError("solver failed")

    run = run_scenario(scenario, failing_adapter)
    assert run["manifest"]["numerical_status"] == "FAILED"
    assert run["result"]["error"]["type"] == "RuntimeError"


def test_scenario_name_and_duration_types_are_validated(tmp_path):
    source = json.loads(Path("configs/underwater.json").read_text(encoding="utf-8"))
    source["duration_days"] = True
    path = tmp_path / "bool-duration.json"
    path.write_text(json.dumps(source), encoding="utf-8")
    with pytest.raises(ValueError, match="duration_days"):
        load_scenario(path)

    source["duration_days"] = 5.0
    source["scenario"] = 123
    path = tmp_path / "bad-name.json"
    path.write_text(json.dumps(source), encoding="utf-8")
    with pytest.raises(ValueError, match="scenario"):
        load_scenario(path)


def test_basic_yaml_scenario_loads(tmp_path):
    yaml = """
scenario: test
geometry: {}
external_medium: air
external_temperature_c: 25
pressure_kpa: 101.3
irradiance:
  value: 100
  unit: umol_photons_m2_s
light_schedule:
  photoperiod_hours: 12
  day_hours: 24
humidity: {}
flow: {}
energy: {}
initial_state:
  biomass_gDW_L: 0.1
  dic_mmolC_L: 2.0
  oxygen_mmol_L: 0.2
  nitrogen_mmol_L: 1.0
  phosphorus_mmol_L: 0.1
duration_days: 1
solver:
  method: RK45
  rtol: 1e-8
  atol: 1e-10
  points: 11
organism_profile: illustrative
maintenance: {}
provenance:
  source: test
"""
    path = tmp_path / "scenario.yaml"
    path.write_text(yaml, encoding="utf-8")
    scenario = load_scenario(path)
    assert scenario["scenario"] == "test"
