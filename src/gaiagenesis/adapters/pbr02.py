"""Adapter for the existing PBR-02 run model."""

from hashlib import sha256
from typing import Any

import pandas as pd

from pbrbiosphere.config import Environment, InitialState, ModelParameters
from pbrbiosphere.simulate import run_simulation
from .contracts import adapter_run


def run(params_payload: dict[str, Any]) -> dict[str, Any]:
    scenario = params_payload["scenario"]
    initial_payload = scenario["initial_state"]
    light = scenario["light_schedule"]

    initial = InitialState(
        biomass=initial_payload["biomass_gDW_L"],
        dic=initial_payload["dic_mmolC_L"],
        oxygen=initial_payload["oxygen_mmol_L"],
        nitrogen=initial_payload["nitrogen_mmol_L"],
        phosphorus=initial_payload["phosphorus_mmol_L"],
    )
    environment = Environment(
        temperature_c=scenario["external_temperature_c"],
        irradiance=scenario["irradiance"]["value"],
        photoperiod_hours=light["photoperiod_hours"],
        day_hours=light["day_hours"],
    )
    frame: pd.DataFrame = run_simulation(
        days=scenario["duration_days"],
        points=scenario["solver"]["points"],
        params=ModelParameters(),
        initial=initial,
        environment=environment,
        method=scenario["solver"]["method"],
        rtol=scenario["solver"]["rtol"],
        atol=scenario["solver"]["atol"],
    )
    rows = frame.to_dict(orient="records")
    canonical = "\n".join(
        ",".join(f"{key}={value}" for key, value in row.items())
        for row in rows
    ).encode("utf-8")
    return {
        "params": params_payload,
        "result": {
            "rows": rows,
            "row_count": len(rows),
            "result_hash": sha256(canonical).hexdigest(),
        },
    }
