<p align="center">
  <img src="./assets/bull-rush.png" width="220" height="220" alt="牛牛冲击">
</p>

<h1 align="center">牛牛冲击 bull_rush</h1>

<p align="center">帕拉斯主题的群内随机冲击小游戏。</p>

## 安装

**最低要求**：Pallas-Bot 4.0 及以上。

将本仓库克隆到 Bot 的 `local/plugins/bull_rush/`，或在控制台插件商店选择 Git 直装。目录名必须为 `bull_rush`。

```bash
git clone https://github.com/TogetsuDo/Pallas-Plugin-bull-rush.git local/plugins/bull_rush
```

重启 Bot 后，控制台「插件」页应出现「牛牛冲击」。

## 怎么使用

1. 发送 `牛牛冲击`，牛牛会发出警告并展示开场图。
2. 15 秒内最多发送 3 次 `牛牛不要`；每次会显示个人入局票数。
3. 窗口结束后按入局票数加权结算。清醒时随机冲击一人；牛牛醉酒时会进入霸体，连续冲击多名不同应战者。

攻击可能是牛角冲撞、源石法术、落空或夺舍剧情。源石法术在牛牛具备群管理权限且目标为普通成员时，可能造成短暂禁言；群主、群管理员和牛牛自身只会看到剧情效果。

## 配置

在控制台对应插件页可热载调整：

| 配置项 | 默认 | 说明 |
| --- | --- | --- |
| `window_sec` | `15` | 应战窗口秒数。 |
| `start_cooldown_sec` | `30` | 同一群再次开局的最短间隔。 |
| `max_ban_sec` | `60` | 源石法术眩晕的最长秒数；设为 `0` 时仅发送剧情。 |
| `max_entries_per_user` | `3` | 每人每局可获得的最多入局票数。 |

## 命令权限

| 命令 | 默认等级 |
| --- | --- |
| `牛牛冲击` | 所有人 |
| `牛牛不要` | 所有人 |

实际权限以控制台「命令权限」配置为准。

## 更新日志

版本变更见 [CHANGELOG.md](./CHANGELOG.md)。

## 社区收录

发布后将 `community-index.entry.json` 的条目提交到 [community-plugin-index](https://github.com/PallasBot/Pallas-Bot-Community-Plugin-Index)。
