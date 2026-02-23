def test_version_exists():
    from synamine import __version__

    assert __version__ == "0.1.0"


def test_version_is_string():
    from synamine import __version__

    assert isinstance(__version__, str)
