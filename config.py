from pydantic import BaseModel, Field

from pallas.api.config import install_hot_reload_config


class Config(BaseModel, extra="ignore"):
    window_sec: int = Field(default=60, ge=10, le=300, description="冲击开局后等待「牛牛不要」的秒数。")
    start_cooldown_sec: int = Field(default=30, ge=15, le=600, description="同一群两次开启冲击的最短间隔秒数。")
    max_ban_sec: int = Field(default=60, ge=0, le=300, description="源石法术眩晕的最长禁言秒数；设为 0 时只发送剧情。")
    max_entries_per_user: int = Field(
        default=3, ge=1, le=6, description="每人每局发送「牛牛不要」可获得的最多入局票数。"
    )


plugin_webui = install_hot_reload_config(Config, config_module=__name__)
get_config = plugin_webui.get
