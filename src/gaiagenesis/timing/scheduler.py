"""Deterministic event scheduler and monotonic clock."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Event:
    name: str
    time_s: float
    payload: dict | None = None

    def validate(self) -> None:
        if not self.name:
            raise ValueError("event name is required")
        if not math.isfinite(self.time_s) or self.time_s < 0:
            raise ValueError("event time_s must be finite and >= 0")


class TimedScheduler:
    def __init__(self, start_s: float = 0.0) -> None:
        if not math.isfinite(start_s) or start_s < 0:
            raise ValueError("start_s must be finite and >= 0")
        self.clock_s = float(start_s)
        self._events: list[Event] = []
        self._advance_count = 0

    def add_event(self, event: Event) -> None:
        event.validate()
        self._events.append(event)
        self._events.sort(key=lambda item: (item.time_s, item.name))

    def split_step(self, requested_step_s: float) -> list[tuple[float, tuple[Event, ...]]]:
        if not math.isfinite(requested_step_s) or requested_step_s <= 0:
            raise ValueError("requested_step_s must be finite and > 0")
        splits: list[tuple[float, tuple[Event, ...]]] = []
        cursor = self.clock_s
        future = [event for event in self._events if event.time_s >= cursor]
        for event in future:
            if event.time_s - cursor > requested_step_s:
                splits.append((requested_step_s, ()))
                cursor += requested_step_s
                while event.time_s - cursor > requested_step_s:
                    splits.append((requested_step_s, ()))
                    cursor += requested_step_s
            if abs(event.time_s - cursor) < 1e-12:
                event_tuple = tuple(
                    item for item in future
                    if abs(item.time_s - cursor) < 1e-12
                )
                splits.append((0.0, event_tuple))
            elif event.time_s > cursor:
                splits.append((event.time_s - cursor, ()))
                cursor = event.time_s
                event_tuple = tuple(
                    item for item in future
                    if abs(item.time_s - cursor) < 1e-12
                )
                splits.append((0.0, event_tuple))
        return splits

    def advance(self, step_s: float) -> float:
        if not math.isfinite(step_s) or step_s < 0:
            raise ValueError("step_s must be finite and >= 0")
        self.clock_s += step_s
        self._advance_count += 1
        return self.clock_s
