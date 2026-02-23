"""XES event log importer (IEEE 1849 standard)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import pandas as pd

from synamine.models.log import EventLog, EventLogSchema

# XES attribute type tag -> value extractor
_XES_VALUE_PARSERS: dict[str, str] = {
    "string": "value",
    "date": "value",
    "int": "value",
    "float": "value",
    "boolean": "value",
    "id": "value",
}


def _parse_attributes(element: ET.Element) -> dict[str, Any]:
    """Extract all XES attributes from an element."""
    attrs: dict[str, Any] = {}
    for child in element:
        tag = child.tag
        if tag in _XES_VALUE_PARSERS:
            key = child.get("key", "")
            value = child.get("value", "")
            if tag == "int":
                attrs[key] = int(value)
            elif tag == "float":
                attrs[key] = float(value)
            elif tag == "boolean":
                attrs[key] = value.lower() == "true"
            else:
                attrs[key] = value
    return attrs


def import_xes(
    path: str | Path,
    schema: EventLogSchema | None = None,
) -> EventLog:
    """Import a XES file as an EventLog.

    Parameters
    ----------
    path : str or Path
        Path to the XES file.
    schema : EventLogSchema, optional
        Column mapping for the output EventLog.
        Defaults to (case_id, activity, timestamp).

    Returns
    -------
    EventLog
        The loaded event log.
    """
    schema = schema or EventLogSchema()
    tree = ET.parse(path)
    root = tree.getroot()

    rows: list[dict[str, Any]] = []

    for trace_elem in root.iter("trace"):
        trace_attrs = _parse_attributes(trace_elem)
        case_id = trace_attrs.get("concept:name", "")

        for event_elem in trace_elem.iter("event"):
            event_attrs = _parse_attributes(event_elem)
            row: dict[str, Any] = {
                schema.case_id: case_id,
                schema.activity: event_attrs.get("concept:name", ""),
                schema.timestamp: event_attrs.get("time:timestamp", ""),
            }
            # Add any extra attributes
            for key, value in event_attrs.items():
                if key not in ("concept:name", "time:timestamp"):
                    row[key] = value
            rows.append(row)

    df = pd.DataFrame(rows)
    return EventLog(df, schema)
