"""Electrical and storage inventory balance."""

import math


def energy_rhs(
    state_of_charge_wh: float,
    capacity_wh: float,
    supply_w: float,
    demand_w: float,
    conversion_efficiency: float = 1.0,
) -> dict[str, float]:
    values = (state_of_charge_wh, capacity_wh, supply_w, demand_w, conversion_efficiency)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("energy values must be finite")
    if state_of_charge_wh < 0 or capacity_wh <= 0:
        raise ValueError("storage state and capacity must be valid")
    if min(supply_w, demand_w) < 0 or not 0 < conversion_efficiency <= 1:
        raise ValueError("energy rates and efficiency must be valid")
    net_wh_h = supply_w * conversion_efficiency - demand_w
    unmet_w = max(0.0, demand_w - supply_w * conversion_efficiency)
    projected = state_of_charge_wh + net_wh_h
    if projected > capacity_wh:
        projected = capacity_wh
    if projected < 0:
        projected = 0.0
    return {
        "d_state_of_charge_wh_h": projected - state_of_charge_wh,
        "unmet_demand_w": unmet_w,
    }
