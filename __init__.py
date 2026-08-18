from nonebot.plugin import PluginMetadata

from pallas.api.commands import command_limit_list, command_limit_row, command_perm_list, command_perm_row
from pallas.api.metadata import (
    PLUGIN_EXTRA_VERSION,
    PLUGIN_HOMEPAGE,
    PLUGIN_MENU_TEMPLATE,
    SCENE_GROUP,
    join_usage,
    knowledge_source_row,
    usage_line,
)

try:
    from . import handlers as _handlers  # noqa: F401
except ImportError:
    import handlers as _handlers  # noqa: F401

PLUGIN_ID = "bull_rush"

__plugin_meta__ = PluginMetadata(
    name="牛牛冲击",
    description="帕拉斯发起冲击，回应者将随机承受牛角或源石法术。",
    usage=join_usage(
        usage_line("牛牛冲击", "发起一轮冲击"),
        usage_line("牛牛不要 / 牛牛应战 / 牛牛迎战", "在应战窗口内入局"),
    ),
    type="application",
    homepage=PLUGIN_HOMEPAGE,
    supported_adapters={"~onebot.v11"},
    extra={
        "help_tag": "fun",
        "version": PLUGIN_EXTRA_VERSION,
        "menu_template": PLUGIN_MENU_TEMPLATE,
        "reload_policy": "metadata",
        "ingress_route": {"passive": True},
        "exact_plaintexts": ["牛牛冲击", "牛牛不要", "牛牛应战", "牛牛迎战"],
        "ingress_fanout": {
            "scope": "always",
            "plaintexts": ["牛牛冲击", "牛牛不要", "牛牛应战", "牛牛迎战"],
        },
        "command_permissions": command_perm_list(
            command_perm_row("bull_rush.start", "牛牛冲击", "everyone"),
            command_perm_row("bull_rush.join", "牛牛不要 / 牛牛应战 / 牛牛迎战", "everyone"),
        ),
        "command_limits": command_limit_list(
            command_limit_row("bull_rush.start", 5),
            command_limit_row("bull_rush.join", 2),
        ),
        "menu_data": [
            {
                "func": "牛牛冲击",
                "trigger_method": "on_message",
                "trigger_scene": SCENE_GROUP,
                "trigger_condition": "牛牛冲击",
                "command_permission": "bull_rush.start",
                "brief_des": "发起一轮随机冲击。",
                "detail_des": "开局后短暂等待，发送「牛牛不要」的成员会成为随机目标。",
            },
            {
                "func": "应战",
                "trigger_method": "on_message",
                "trigger_scene": SCENE_GROUP,
                "trigger_condition": "牛牛不要 / 牛牛应战 / 牛牛迎战",
                "command_permission": "bull_rush.join",
                "brief_des": "加入当前冲击。",
                "detail_des": "窗口结束时，牛牛会从回应者中随机选择目标。",
            },
        ],
        "knowledge_sources": [
            knowledge_source_row(
                source_id="bull_rush.faq",
                title="牛牛冲击说明",
                description="帕拉斯主题的群内随机冲击玩法",
                chunks=[
                    {
                        "title": "怎么玩",
                        "content": (
                            "发送「牛牛冲击」开局；短暂等待期间发送「牛牛不要」「牛牛应战」或「牛牛迎战」"
                            "即可入局，之后自动结算。"
                        ),
                        "keywords": "冲击,不要,应战,迎战,加入,怎么玩",
                    }
                ],
            )
        ],
    },
)
