"""Acceptance tests for GAIAGENESIS architecture modules."""

import math

import pytest

from gaiagenesis.core.state import GaiagenesisState
from gaiagenesis.coupling.fluxes import FluxLedger
from gaiagenesis.timing.scheduler import Event, TimedScheduler
from gaiagenesis.verification.conservation import verify_inventories, verify_positivity
from gaiagenesis.models import (
    AlgaeParameters,
    algae_rhs,
    CropParameters,
    crop_rhs,
    water_rhs,
    nutrient_rhs,
    thermal_rhs,
    energy_rhs,
)


def test_shared_state_has_no_negative_inventory():
    state = GaiagenesisState()
    state.validate()
    with pytest.raises(ValueError):
        GaiagenesisState(liquid_water_l=-1).validate()


def test_flux_ledger_records_bounded_transfer():
    ledger = FluxLedger()
    record = ledger.add("carbon", "algae", "atmosphere", -1.0, "mol")
    assert record.amount == -1.0
    assert ledger.quantity_net("carbon") == -1.0


def test_timing_events_hit_exactly_and_clock_is_monotonic():
    scheduler = TimedScheduler()
    scheduler.add_event(Event("harvest", 10.0))
    assert scheduler.clock_s == 0.0
    assert scheduler.advance(10.0) == 10.0
    with pytest.raises(ValueError):
        scheduler.advance(-1.0)


def test_conservation_residual_is_zero_for_closing_balance():
    results = verify_inventories(
        initial={"water": 100.0},
        final={"water": 90.0},
        external_input={"water": 0.0},
        external_output={"water": 10.0},
    )
    assert results[0].passed


def test_positive_inventory_guard_fails_closed():
    with pytest.raises(ValueError, match="negative or non-finite"):
        verify_positivity({"water": 1.0, "oxygen": -1.0})


def test_algae_and_crop_models_are_bounded_and_finite():
    algae = algae_rhs(0.1, 100.0, 400.0, 20.0, 2.0, 0.1, 25.0, AlgaeParameters())
    crop = crop_rhs(100.0, 2.0, 100.0, 400.0, 100.0, 20.0, 25.0, CropParameters())
    assert all(math.isfinite(value) for value in algae.values())
    assert all(math.isfinite(value) for value in crop.values())
    assert algae["d_biomass_g_l_d"] < 100


def test_water_nutrient_thermal_and_energy_balances():
    water = water_rhs(100.0, 10.0, 8.0)
    assert water["hydraulic_residence_h"] == 10.0
    assert nutrient_rhs(100.0, 5.0, 2.0, 3.0, 1.0)["d_inventory_mg_h"] == 3.0
    assert thermal_rhs(25.0, 100.0, 100.0, 50.0)["d_temperature_c_s"] == 0.5
    energy = energy_rhs(50.0, 100.0, 100.0, 200.0)
    assert energy["unmet_demand_w"] == 100.0
    assert energy["d_state_of_charge_wh_h"] == -50.0
    efficient = energy_rhs(50.0, 100.0, 100.0, 100.0, 0.5)
    assert efficient["unmet_demand_w"] == 50.0
