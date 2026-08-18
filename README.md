<p align="center">
  <img src="./assets/icon.png" width="220" height="220" alt="牛牛冲击">
</p>

<h1 align="center">牛牛冲击 bull_rush</h1>

<p align="center">帕拉斯主题的群内随机冲击小游戏。</p>

<p align="center">
  <img alt="社区插件" src="https://img.shields.io/badge/%E7%A4%BE%E5%8C%BA%E6%8F%92%E4%BB%B6-4B5563">
  <img alt="版本" src="https://img.shields.io/github/v/tag/TogetsuDo/Pallas-Plugin-bull-rush?label=%E7%89%88%E6%9C%AC&color=2563EB">
  <img alt="Pallas" src="https://img.shields.io/badge/Pallas-%3E%3D4.0-2563EB">
</p>

## 安装

**最低要求**：Pallas-Bot 4.0 及以上。

任选其一：在控制台「插件商店 → 社区插件」安装，或将本仓库克隆到 Bot 的 `local/plugins/bull_rush/`。目录名必须为 `bull_rush`。

```bash
git clone https://github.com/TogetsuDo/Pallas-Plugin-bull-rush.git local/plugins/bull_rush
```

重启 Bot 后，控制台「插件」页应出现「牛牛冲击」。

## 怎么使用

1. 发送 `牛牛冲击`，牛牛会发出警告并展示开场图。
2. 60 秒内最多发送 3 次 `牛牛不要` / `牛牛应战` / `牛牛迎战`；每次会显示个人入局票数。
3. 窗口结束后按入局票数加权结算。清醒时随机冲击一人；牛牛醉酒时会进入霸体，连续冲击多名不同应战者。

攻击可能是牛角冲撞、源石法术、落空或夺舍剧情。源石法术在牛牛具备群管理权限且目标为普通成员时，可能造成短暂禁言；群主、群管理员和牛牛自身只会看到剧情效果。

## 配置

在控制台对应插件页可热载调整：

| 配置项 | 默认 | 说明 |
| --- | --- | --- |
| `window_sec` | `60` | 应战窗口秒数。 |
| `start_cooldown_sec` | `30` | 同一群再次开局的最短间隔。 |
| `max_ban_sec` | `60` | 源石法术眩晕的最长秒数；设为 `0` 时仅发送剧情。 |
| `max_entries_per_user` | `3` | 每人每局可获得的最多入局票数。 |

## 命令权限

| 命令 | 默认等级 |
| --- | --- |
| `牛牛冲击` | 所有人 |
| `牛牛不要` / `牛牛应战` / `牛牛迎战` | 所有人 |

实际权限以控制台「命令权限」配置为准。

## 已知限制

- 玩法仅响应明确命令，不会因 @牛牛 或智能对话自动触发。
- 源石法术的禁言只对普通成员尝试执行；牛牛没有群管理权限时会自动降级为剧情效果。
- 同一人重复入局会增加被抽取的权重，但醉酒霸体的多次攻击不会重复命中同一人。
- 窗口内无人发送「牛牛不要」时，牛牛会提示「无人应战，冲击结束」。
- 多只牛牛同群时，本局由收到开局命令的那只牛接管收票与结算，避免重复开局。

## 更新日志

版本变更见 [CHANGELOG.md](./CHANGELOG.md)。

## 社区收录

发布后将 `community-index.entry.json` 的条目提交到 [community-plugin-index](https://github.com/PallasBot/Pallas-Bot-Community-Plugin-Index)。
