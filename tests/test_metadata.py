from __init__ import __plugin_meta__


def test_metadata_declares_group_admin_owner_without_fanout() -> None:
    extra = __plugin_meta__.extra
    assert extra["ingress_route"]["passive"] is True
    assert extra["ingress_route"]["required_bot_capability"] == "group_admin"
    assert "ingress_fanout" not in extra
    assert "command_permissions" not in extra
    assert extra["exact_plaintexts"] == ["牛牛冲击", "牛牛不要", "牛牛应战", "牛牛迎战"]
    assert extra["version"] == "0.4.0"
