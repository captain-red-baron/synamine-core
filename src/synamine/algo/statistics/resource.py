"""Resource statistics."""

from __future__ import annotations

from synamine.models.log import EventLog


def get_resource_workload(log: EventLog) -> dict[str, int] | None:
    """Get event count per resource.

    Returns
    -------
    dict[str, int] | None
        Mapping from resource name to event count, or ``None`` if no
        resource column is configured in the schema.
    """
    schema = log.schema
    if schema.resource is None or schema.resource not in log.df.columns:
        return None

    return log.df[schema.resource].value_counts().to_dict()


def get_resource_activity_matrix(log: EventLog) -> dict[str, dict[str, int]] | None:
    """Get activity counts per resource.

    Returns
    -------
    dict[str, dict[str, int]] | None
        ``{resource: {activity: count}}``, or ``None`` if no resource
        column is configured in the schema.
    """
    schema = log.schema
    if schema.resource is None or schema.resource not in log.df.columns:
        return None

    result: dict[str, dict[str, int]] = {}
    for (resource, activity), sub in log.df.groupby([schema.resource, schema.activity], sort=False):
        result.setdefault(str(resource), {})[str(activity)] = len(sub)

    return result
