"""Illustrative reduced crop growth model; not biologically validated."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CropParameters:
    growth_d: float = 0.08
    respiration_d: float = 0.01
    water_use_g_per_g_d: float = 250.0
    nitrogen_uptake_g_per_g_d: float = 0.025
    phosphorus_uptake_g_per_g_d: float = 0.003

    def validate(self) -> None:
        for name, value in vars(self).items():
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")


def crop_rhs(
    shoot_biomass_g: float,
    leaf_area_index: float,
    light_umol_m2_s: float,
    co2_pa: float,
    water_l: float,
    nitrate_mg_n_l: float,
    temperature_c: float,
    params: CropParameters | None = None,
) -> dict[str, float]:
    p = params or CropParameters()
    p.validate()
    values = (shoot_biomass_g, leaf_area_index, light_umol_m2_s, co2_pa,
              water_l, nitrate_mg_n_l, temperature_c)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("crop inputs must be finite")
    if min(values[:6]) < 0:
        raise ValueError("crop inventories and inputs must be >= 0")

    light_factor = light_umol_m2_s / (light_umol_m2_s + 300.0)
    co2_factor = co2_pa / (co2_pa + 400.0)
    resource_factor = min(1.0, water_l, nitrate_mg_n_l / 50.0)
    temperature_factor = max(0.0, 1.0 - abs(temperature_c - 25.0) / 25.0)
    net_growth_g_d = shoot_biomass_g * p.growth_d * light_factor * co2_factor * resource_factor * temperature_factor
    net_growth_g_d -= shoot_biomass_g * p.respiration_d
    net_growth_g_d = max(0.0, net_growth_g_d)
    transpiration_l_d = net_growth_g_d * p.water_use_g_per_g_d / 1000.0
    nitrogen_uptake_g_d = net_growth_g_d * p.nitrogen_uptake_g_per_g_d
    phosphorus_uptake_g_d = net_growth_g_d * p.phosphorus_uptake_g_per_g_d
    return {
        "d_shoot_biomass_g_d": net_growth_g_d,
        "transpiration_l_d": transpiration_l_d,
        "nitrogen_uptake_g_d": nitrogen_uptake_g_d,
        "phosphorus_uptake_g_d": phosphorus_uptake_g_d,
    }
