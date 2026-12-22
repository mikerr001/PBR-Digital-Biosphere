"""Run the baseline and standard engineering scenarios."""
from pathlib import Path
import json
import sys
import re
from .simulate import run_simulation, save_results
from .plots import plot_results
from .scenarios import run_standard_scenarios
from gaiagenesis.adapters.pbr02 import run as run_pbr02_adapter
from gaiagenesis.orchestrator.runner import run_scenario, write_receipt
from gaiagenesis.scenarios.loader import load_scenario


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--gaiagenesis":
        if len(sys.argv) == 4 and sys.argv[2] == "--scenario":
            scenario_paths = [Path(sys.argv[3])]
        elif len(sys.argv) == 3 and sys.argv[2] == "--all":
            scenario_paths = [
                Path("configs/underwater.json"),
                Path("configs/desert.json"),
            ]
        else:
            raise SystemExit(
                "usage: python -m pbrbiosphere --gaiagenesis "
                "[--scenario <path> | --all]"
            )
        for scenario_path in scenario_paths:
            scenario = load_scenario(scenario_path)
            run = run_scenario(scenario, run_pbr02_adapter)
            scenario_name = re.sub(r"[^A-Za-z0-9_-]", "_", str(scenario["scenario"])) or "scenario"
            receipt_path = write_receipt(
                run, Path("task-receipts") / f"{scenario_name}-run.json"
            )
            print(json.dumps(run["manifest"], indent=2))
            print(f"Receipt: {receipt_path}")
        return

    results_dir = Path("results")
    baseline = run_simulation()
    baseline_path = save_results(baseline, str(results_dir))
    figures = plot_results(baseline)

    scenario_dir = results_dir / "scenarios"
    scenario_dir.mkdir(parents=True, exist_ok=True)
    scenarios = run_standard_scenarios()
    for name, frame in scenarios.items():
        frame.to_csv(scenario_dir / f"{name}.csv", index=False)

    print("PBR-02 reduced-model runs complete.")
    print("WARNING: default parameters are illustrative software assumptions, not validated organism data.")
    print(f"Baseline CSV: {baseline_path}")
    print(f"Scenario CSVs: {scenario_dir}")
    for path in figures:
        print(f"Figure: {path}")


if __name__ == "__main__":
    main()
