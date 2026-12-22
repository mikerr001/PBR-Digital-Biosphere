"""Element-specific nutrient inventory balance."""

import math


def nutrient_rhs(
    inventory_mg: float,
    additions_mg_h: float,
    recovery_mg_h: float,
    uptake_mg_h: float,
    export_mg_h: float,
) -> dict[str, float]:
    values = (inventory_mg, additions_mg_h, recovery_mg_h, uptake_mg_h, export_mg_h)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("nutrient values must be finite")
    if inventory_mg < 0 or min(additions_mg_h, recovery_mg_h, uptake_mg_h, export_mg_h) < 0:
        raise ValueError("nutrient inventory and rates must be >= 0")
    return {
        "d_inventory_mg_h": additions_mg_h + recovery_mg_h - uptake_mg_h - export_mg_h,
    }
