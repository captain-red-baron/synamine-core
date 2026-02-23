"""Event log data models -- DataFrame-first design."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import pandas as pd

from synamine.utils.constants import DEFAULT_ACTIVITY, DEFAULT_CASE_ID, DEFAULT_TIMESTAMP


@dataclass(frozen=True, slots=True)
class EventLogSchema:
    """Defines the column mapping for an event log DataFrame."""

    case_id: str = DEFAULT_CASE_ID
    activity: str = DEFAULT_ACTIVITY
    timestamp: str = DEFAULT_TIMESTAMP
    resource: str | None = None
    cost: str | None = None
    lifecycle: str | None = None
    extra_attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Event:
    """A single event within a trace."""

    activity: str
    timestamp: datetime
    resource: str | None = None
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Trace:
    """An ordered sequence of events belonging to a single case."""

    case_id: str
    events: tuple[Event, ...]
    attributes: dict[str, Any] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self) -> Iterator[Event]:
        return iter(self.events)

    @property
    def activities(self) -> tuple[str, ...]:
        return tuple(e.activity for e in self.events)

    @property
    def duration(self) -> float | None:
        if len(self.events) >= 2:
            return (self.events[-1].timestamp - self.events[0].timestamp).total_seconds()
        return None


class EventLog:
    """
    Primary event log representation, backed by a pandas DataFrame.

    All algorithms accept EventLog. Internally wraps a DataFrame for
    performance; exposes trace-level iteration for convenience.
    """

    def __init__(
        self,
        data: pd.DataFrame,
        schema: EventLogSchema | None = None,
    ) -> None:
        self._data = data.copy()
        self._schema = schema or EventLogSchema()
        self._validate()

    def _validate(self) -> None:
        required = [self._schema.case_id, self._schema.activity, self._schema.timestamp]
        missing = [c for c in required if c not in self._data.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        if not pd.api.types.is_datetime64_any_dtype(self._data[self._schema.timestamp]):
            try:
                self._data[self._schema.timestamp] = pd.to_datetime(
                    self._data[self._schema.timestamp]
                )
            except ValueError:
                # Mixed timezones -- normalize to UTC
                self._data[self._schema.timestamp] = pd.to_datetime(
                    self._data[self._schema.timestamp], utc=True
                )

    @property
    def schema(self) -> EventLogSchema:
        return self._schema

    @property
    def case_id_column(self) -> str:
        return self._schema.case_id

    @property
    def activity_column(self) -> str:
        return self._schema.activity

    @property
    def timestamp_column(self) -> str:
        return self._schema.timestamp

    def to_dataframe(self) -> pd.DataFrame:
        return self._data.copy()

    @property
    def df(self) -> pd.DataFrame:
        return self._data

    def __len__(self) -> int:
        return self._data[self._schema.case_id].nunique()

    def __iter__(self) -> Iterator[Trace]:
        for case_id, group in self._data.groupby(self._schema.case_id, sort=False):
            events = tuple(
                Event(
                    activity=row[self._schema.activity],
                    timestamp=row[self._schema.timestamp],
                    resource=(row.get(self._schema.resource) if self._schema.resource else None),
                    attributes={
                        k: v
                        for k, v in row.items()
                        if k
                        not in {
                            self._schema.case_id,
                            self._schema.activity,
                            self._schema.timestamp,
                        }
                    },
                )
                for _, row in group.sort_values(self._schema.timestamp).iterrows()
            )
            yield Trace(case_id=str(case_id), events=events)

    @property
    def num_events(self) -> int:
        return len(self._data)

    @property
    def num_cases(self) -> int:
        return self._data[self._schema.case_id].nunique()

    @property
    def activities(self) -> list[str]:
        return self._data[self._schema.activity].unique().tolist()

    def __repr__(self) -> str:
        return (
            f"EventLog(cases={self.num_cases}, events={self.num_events}, "
            f"activities={len(self.activities)})"
        )
