"""Illustrative atmosphere inventory balance."""

import math


def atmosphere_rhs(
    oxygen_kpa: float,
    co2_pa: float,
    water_vapour_kpa: float,
    volume_m3: float,
    oxygen_flux_mmol_s: float,
    co2_flux_mmol_s: float,
    water_flux_l_s: float,
) -> dict[str, float]:
    values = (oxygen_kpa, co2_pa, water_vapour_kpa, volume_m3,
              oxygen_flux_mmol_s, co2_flux_mmol_s, water_flux_l_s)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("atmosphere inputs must be finite")
    if volume_m3 <= 0:
        raise ValueError("volume_m3 must be > 0")
    if min(oxygen_kpa, co2_pa, water_vapour_kpa) < 0:
        raise ValueError("atmosphere inventories must be >= 0")
    # Conversion is deliberately proportional; exact ideal-gas conversions
    # require scenario pressure and molar inventory mapping.
    return {
        "d_oxygen_kpa_s": oxygen_flux_mmol_s / max(volume_m3 * 44.64, 1e-12),
        "d_co2_pa_s": co2_flux_mmol_s / max(volume_m3 * 44.64, 1e-12),
        "d_water_vapour_kpa_s": water_flux_l_s / max(volume_m3, 1e-12),
    }
