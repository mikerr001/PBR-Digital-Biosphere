"""Canonical flux ledger and equal-and-opposite transfer checks."""

from dataclasses import dataclass
from typing import Iterable
import math


@dataclass(frozen=True)
class FluxRecord:
    quantity: str
    source: str
    receiver: str
    amount: float
    units: str

    def validate(self) -> None:
        if not self.quantity or not self.source or not self.receiver:
            raise ValueError("quantity, source and receiver are required")
        if not math.isfinite(self.amount):
            raise ValueError("flux amount must be finite")


class FluxLedger:
    """Records signed source-to-receiver transfers.

    A positive transfer leaves ``source`` only conceptually; coupled inventories
    should apply it once to the source and once with the opposite sign to the
    receiver. External transfers have source or receiver ``external:*``.
    """

    def __init__(self) -> None:
        self._records: list[FluxRecord] = []

    def add(
        self,
        quantity: str,
        source: str,
        receiver: str,
        amount: float,
        units: str,
    ) -> FluxRecord:
        record = FluxRecord(quantity, source, receiver, float(amount), units)
        record.validate()
        self._records.append(record)
        return record

    @property
    def records(self) -> tuple[FluxRecord, ...]:
        return tuple(self._records)

    def quantity_net(self, quantity: str) -> float:
        return sum(r.amount for r in self._records if r.quantity == quantity)

    def internal_cancel_residual(self, quantity: str) -> float:
        records = [r for r in self._records if r.quantity == quantity]
        internal = [r for r in records if not r.source.startswith("external:")
                    and not r.receiver.startswith("external:")]
        unmatched: list[FluxRecord] = []
        residual = 0.0
        for record in internal:
            pair_index = next(
                (
                    index for index, candidate in enumerate(unmatched)
                    if candidate.source == record.receiver
                    and candidate.receiver == record.source
                    and candidate.units == record.units
                    and math.isclose(candidate.amount, -record.amount, rel_tol=1e-9, abs_tol=1e-12)
                ),
                None,
            )
            if pair_index is None:
                unmatched.append(record)
            else:
                unmatched.pop(pair_index)
        residual = sum(record.amount for record in unmatched)
        return residual
