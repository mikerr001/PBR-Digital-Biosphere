"""Lumped thermal inventory balance."""

import math


def thermal_rhs(
    temperature_c: float,
    heat_capacity_j_per_c: float,
    heat_input_w: float,
    heat_output_w: float,
) -> dict[str, float]:
    values = (temperature_c, heat_capacity_j_per_c, heat_input_w, heat_output_w)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("thermal values must be finite")
    if heat_capacity_j_per_c <= 0:
        raise ValueError("heat_capacity_j_per_c must be > 0")
    if heat_input_w < 0 or heat_output_w < 0:
        raise ValueError("heat rates must be >= 0")
    return {
        "d_temperature_c_s": (heat_input_w - heat_output_w) / heat_capacity_j_per_c,
    }
