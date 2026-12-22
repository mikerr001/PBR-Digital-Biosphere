"""Canonical GAIAGENESIS shared state vector."""

from dataclasses import asdict, dataclass
import math
from typing import Iterable


@dataclass(frozen=True)
class GaiagenesisState:
    liquid_water_l: float = 0.0
    algal_biomass_g: float = 0.0
    crop_root_biomass_g: float = 0.0
    crop_shoot_biomass_g: float = 0.0
    atmosphere_oxygen_kpa: float = 20.0
    atmosphere_co2_pa: float = 400.0
    atmosphere_n2_kpa: float = 79.0
    water_vapour_kpa: float = 1.0
    gas_pressure_kpa: float = 101.3
    gas_temperature_c: float = 25.0
    reactor_temperature_c: float = 25.0
    canopy_temperature_c: float = 25.0
    wall_temperature_c: float = 25.0
    nitrate_mg_n_l: float = 0.0
    ammonium_mg_n_l: float = 0.0
    phosphate_mg_p_l: float = 0.0
    potassium_mg_k_l: float = 0.0
    dissolved_oxygen_mg_l: float = 0.0
    water_ph: float = 7.0
    electrical_conductivity_ms_cm: float = 1.0
    thermal_energy_j: float = 0.0
    storage_state_of_charge_wh: float = 0.0
    electrical_demand_w: float = 0.0
    circadian_phase_h: float = 0.0
    simulation_clock_s: float = 0.0

    def validate(self) -> None:
        for name, value in asdict(self).items():
            if not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        nonnegative = (
            "liquid_water_l", "algal_biomass_g", "crop_root_biomass_g",
            "crop_shoot_biomass_g", "atmosphere_oxygen_kpa",
            "atmosphere_co2_pa", "atmosphere_n2_kpa", "water_vapour_kpa",
            "nitrate_mg_n_l", "ammonium_mg_n_l", "phosphate_mg_p_l",
            "potassium_mg_k_l", "dissolved_oxygen_mg_l", "thermal_energy_j",
            "storage_state_of_charge_wh", "electrical_demand_w",
        )
        for name in nonnegative:
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be >= 0")
        if not 0 <= self.circadian_phase_h < 24:
            raise ValueError("circadian_phase_h must be in [0, 24)")
        if self.simulation_clock_s < 0:
            raise ValueError("simulation_clock_s must be monotonic and >= 0")
        if not 0 < self.gas_pressure_kpa:
            raise ValueError("gas_pressure_kpa must be > 0")
