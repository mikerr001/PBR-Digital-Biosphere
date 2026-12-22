"""Simple water inventory and hydraulic-residence model."""

import math


def water_rhs(
    volume_l: float,
    inflow_l_h: float,
    outflow_l_h: float,
    internal_makeup_l_h: float = 0.0,
    losses_l_h: float = 0.0,
) -> dict[str, float]:
    values = (volume_l, inflow_l_h, outflow_l_h, internal_makeup_l_h, losses_l_h)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("water values must be finite")
    if volume_l < 0 or min(inflow_l_h, outflow_l_h, internal_makeup_l_h, losses_l_h) < 0:
        raise ValueError("water inventory and flows must be >= 0")
    residence_h = volume_l / inflow_l_h if inflow_l_h > 0 else math.inf
    return {
        "d_volume_l_h": inflow_l_h + internal_makeup_l_h - outflow_l_h - losses_l_h,
        "hydraulic_residence_h": residence_h,
    }
