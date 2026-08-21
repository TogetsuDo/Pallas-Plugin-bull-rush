def pytest_configure(config):  # noqa: ARG001
    """Initialize NoneBot before running tests."""
    import nonebot

    try:
        nonebot.get_driver()
    except ValueError:
        nonebot.init()
