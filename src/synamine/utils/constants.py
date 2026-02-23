"""Standard column names and defaults used throughout synamine."""

from typing import Final

# Standard XES column names
CASE_ID: Final[str] = "case:concept:name"
ACTIVITY: Final[str] = "concept:name"
TIMESTAMP: Final[str] = "time:timestamp"
RESOURCE: Final[str] = "org:resource"
LIFECYCLE: Final[str] = "lifecycle:transition"
COST: Final[str] = "cost:total"

# Default column names (for CSV/user data)
DEFAULT_CASE_ID: Final[str] = "case_id"
DEFAULT_ACTIVITY: Final[str] = "activity"
DEFAULT_TIMESTAMP: Final[str] = "timestamp"
