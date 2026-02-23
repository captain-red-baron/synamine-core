from synamine.utils.constants import DEFAULT_ACTIVITY, DEFAULT_CASE_ID, DEFAULT_TIMESTAMP


def test_default_column_names():
    assert DEFAULT_CASE_ID == "case_id"
    assert DEFAULT_ACTIVITY == "activity"
    assert DEFAULT_TIMESTAMP == "timestamp"
