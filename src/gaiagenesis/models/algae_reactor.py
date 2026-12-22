"""Illustrative reduced algae reactor model; not biologically validated."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class AlgaeParameters:
    mu_max_d: float = 0.35
    decay_d: float = 0.01
    light_half_saturation: float = 100.0
    nitrate_half_saturation_mg_l: float = 10.0
    phosphate_half_saturation_mg_l: float = 1.0
    carbon_fraction: float = 0.40
    nitrogen_fraction: float = 0.08
    phosphorus_fraction: float = 0.008

    def validate(self) -> None:
        for name, value in vars(self).items():
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and >= 0")
        if self.mu_max_d <= 0 or self.light_half_saturation <= 0:
            raise ValueError("mu_max_d and light_half_saturation must be > 0")


def algae_rhs(
    biomass_g_l: float,
    light_umol_m2_s: float,
    co2_pa: float,
    nitrate_mg_n_l: float,
    phosphate_mg_p_l: float,
    dilution_d: float,
    temperature_c: float,
    params: AlgaeParameters | None = None,
) -> dict[str, float]:
    """Return illustrative ARCH_EXPLORE biomass and uptake fluxes."""
    p = params or AlgaeParameters()
    p.validate()
    values = (biomass_g_l, light_umol_m2_s, co2_pa, nitrate_mg_n_l,
              phosphate_mg_p_l, dilution_d, temperature_c)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("algae inputs must be finite")
    if min(biomass_g_l, light_umol_m2_s, co2_pa, nitrate_mg_n_l,
           phosphate_mg_p_l, dilution_d) < 0:
        raise ValueError("algae inventories and rates must be >= 0")

    light_factor = light_umol_m2_s / (light_umol_m2_s + p.light_half_saturation)
    nitrate_factor = nitrate_mg_n_l / (nitrate_mg_n_l + p.nitrate_half_saturation_mg_l)
    phosphate_factor = phosphate_mg_p_l / (phosphate_mg_p_l + p.phosphate_half_saturation_mg_l)
    co2_factor = co2_pa / (co2_pa + 400.0)
    temperature_factor = max(0.0, 1.0 - abs(temperature_c - 25.0) / 30.0)
    mu = p.mu_max_d * light_factor * nitrate_factor * phosphate_factor * co2_factor * temperature_factor
    growth_g_l_d = mu * biomass_g_l
    loss_g_l_d = (p.decay_d + dilution_d) * biomass_g_l
    nitrogen_uptake_mg_l_d = growth_g_l_d * 1000.0 * p.nitrogen_fraction
    phosphorus_uptake_mg_l_d = growth_g_l_d * 1000.0 * p.phosphorus_fraction
    carbon_uptake_mg_l_d = growth_g_l_d * 1000.0 * p.carbon_fraction
    return {
        "d_biomass_g_l_d": growth_g_l_d - loss_g_l_d,
        "nitrogen_uptake_mg_l_d": nitrogen_uptake_mg_l_d,
        "phosphorus_uptake_mg_l_d": phosphorus_uptake_mg_l_d,
        "carbon_uptake_mg_l_d": carbon_uptake_mg_l_d,
    }
