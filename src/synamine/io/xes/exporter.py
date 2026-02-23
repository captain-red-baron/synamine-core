"""XES event log exporter (IEEE 1849 standard)."""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

from synamine.models.log import EventLog


def export_xes(log: EventLog, path: str | Path) -> None:
    """Export an EventLog to a XES file.

    Parameters
    ----------
    log : EventLog
        The event log to export.
    path : str or Path
        Output file path.
    """
    root = ET.Element("log")
    root.set("xes.version", "1849.2016")
    root.set("xes.features", "")

    # Add standard extensions
    for name, prefix, uri in [
        ("Concept", "concept", "http://www.xes-standard.org/concept.xesext"),
        ("Time", "time", "http://www.xes-standard.org/time.xesext"),
        ("Organizational", "org", "http://www.xes-standard.org/org.xesext"),
    ]:
        ext = ET.SubElement(root, "extension")
        ext.set("name", name)
        ext.set("prefix", prefix)
        ext.set("uri", uri)

    schema = log.schema
    df = log.df
    extra_cols = [
        c for c in df.columns if c not in {schema.case_id, schema.activity, schema.timestamp}
    ]

    for case_id, group in df.groupby(schema.case_id, sort=False):
        trace_elem = ET.SubElement(root, "trace")
        name_attr = ET.SubElement(trace_elem, "string")
        name_attr.set("key", "concept:name")
        name_attr.set("value", str(case_id))

        for _, row in group.sort_values(schema.timestamp).iterrows():
            event_elem = ET.SubElement(trace_elem, "event")

            # Activity
            act_attr = ET.SubElement(event_elem, "string")
            act_attr.set("key", "concept:name")
            act_attr.set("value", str(row[schema.activity]))

            # Timestamp
            ts = row[schema.timestamp]
            ts_str = (
                pd.Timestamp(ts).isoformat() if not isinstance(ts, str) else ts
            )
            ts_attr = ET.SubElement(event_elem, "date")
            ts_attr.set("key", "time:timestamp")
            ts_attr.set("value", ts_str)

            # Extra attributes
            for col in extra_cols:
                val = row[col]
                if pd.notna(val):
                    str_attr = ET.SubElement(event_elem, "string")
                    str_attr.set("key", col)
                    str_attr.set("value", str(val))

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="unicode", xml_declaration=True)
