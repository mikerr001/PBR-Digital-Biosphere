"""Inventory, positivity and numerical residual diagnostics."""

from dataclasses import dataclass
from typing import Iterable, Mapping
import math


@dataclass(frozen=True)
class ConservationResult:
    quantity: str
    residual: float
    tolerance: float
    units: str

    @property
    def passed(self) -> bool:
        return math.isfinite(self.residual) and abs(self.residual) <= self.tolerance


def verify_inventories(
    initial: Mapping[str, float],
    final: Mapping[str, float],
    external_input: Mapping[str, float],
    external_output: Mapping[str, float],
    internal_sources: Mapping[str, float] | None = None,
    internal_sinks: Mapping[str, float] | None = None,
    tolerances: Mapping[str, float] | None = None,
    units: Mapping[str, str] | None = None,
) -> list[ConservationResult]:
    """Compute dX = inputs - outputs + sources - sinks residual."""
    internal_sources = internal_sources or {}
    internal_sinks = internal_sinks or {}
    tolerances = tolerances or {}
    units = units or {}
    quantities = set(initial) | set(final) | set(external_input) | set(external_output)
    quantities |= set(internal_sources) | set(internal_sinks)
    results = []
    for quantity in sorted(quantities):
        predicted_change = (
            external_input.get(quantity, 0.0)
            - external_output.get(quantity, 0.0)
            + internal_sources.get(quantity, 0.0)
            - internal_sinks.get(quantity, 0.0)
        )
        actual_change = final.get(quantity, 0.0) - initial.get(quantity, 0.0)
        residual = actual_change - predicted_change
        tolerance = tolerances.get(quantity, 1e-8)
        results.append(ConservationResult(
            quantity, residual, tolerance, units.get(quantity, "declared")
        ))
    return results


def verify_positivity(values: Mapping[str, float]) -> dict[str, float]:
    failures = {}
    for name, value in values.items():
        if not math.isfinite(value) or value < 0:
            failures[name] = value
    if failures:
        raise ValueError("negative or non-finite inventory: " + ", ".join(failures))
    return dict(values)
