from __future__ import annotations

import asyncio
import random
import time

from nonebot import logger, on_message
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, MessageSegment
from nonebot.exception import ActionFailed
from nonebot.rule import Rule

from pallas.api.logging import format_plugin_event
from pallas.api.perm import group_message_permission_for_command
from pallas.api.platform import resolve_group_admin_capability
from pallas.core.platform.multi_bot.dedup import try_claim_group_message_once

try:
    from .config import get_config
    from .game import BullRushGame, RushAttack, RushEffect
    from .texts import OPENING_TEXT, render_attack_text, render_join_text, resized_opening_image
except ImportError:
    from game import BullRushGame, RushAttack, RushEffect  # noqa: TC002
    from texts import OPENING_TEXT, render_attack_text, render_join_text, resized_opening_image  # noqa: TC002

    from config import get_config  # noqa: TC002

_START_PLUGIN = "bull_rush_start"
_JOIN_PLUGIN = "bull_rush_join"
_SETTLE_PLUGIN = "bull_rush_settle"

GAME = BullRushGame()

# 每群结算任务引用，避免被 GC 回收导致窗口到期不结算。
_settle_tasks: dict[int, asyncio.Task[None]] = {}
_settle_lock = asyncio.Lock()


async def is_bull_rush_start(event: GroupMessageEvent) -> bool:
    if event.get_plaintext().strip() != "牛牛冲击":
        return False
    try:
        return await resolve_group_admin_capability(event.group_id, int(event.self_id)) is True
    except Exception as e:
        logger.debug("bull_rush: bot admin check failed bot=[{}] group=[{}]: {}", event.self_id, event.group_id, e)
        return False


_JOIN_TRIGGERS = ("牛牛不要", "牛牛应战", "牛牛迎战")


async def is_bull_rush_join(event: GroupMessageEvent) -> bool:
    return event.get_plaintext().strip() in _JOIN_TRIGGERS


start_matcher = on_message(
    rule=Rule(is_bull_rush_start),
    permission=group_message_permission_for_command("bull_rush.start"),
    priority=5,
    block=True,
)
join_matcher = on_message(
    rule=Rule(is_bull_rush_join),
    permission=group_message_permission_for_command("bull_rush.join"),
    priority=5,
    block=True,
)


@start_matcher.handle()
async def handle_start(bot: Bot, event: GroupMessageEvent) -> None:
    config = get_config()
    now = time.monotonic()
    if not await try_claim_group_message_once(
        _START_PLUGIN,
        event.group_id,
        event.user_id,
        event.get_plaintext(),
        event.time,
    ):
        return
    if not GAME.open(
        event.group_id,
        now=now,
        window_sec=config.window_sec,
        cooldown_sec=config.start_cooldown_sec,
    ):
        return
    logger.info(
        format_plugin_event(
            "bull_rush_start",
            f"Bot [{event.self_id}] opened a bull rush in group [{event.group_id}]",
        )
    )
    await start_matcher.send(OPENING_TEXT)
    await start_matcher.send(MessageSegment.image(file=resized_opening_image(max_side=160)))
    _settle_tasks[event.group_id] = asyncio.create_task(
        settle_after_window(bot, event.self_id, event.group_id, config.window_sec),
        name=f"bull_rush_settle:{event.group_id}",
    )


@join_matcher.handle()
async def handle_join(bot: Bot, event: GroupMessageEvent) -> None:
    config = get_config()
    if not await try_claim_group_message_once(
        _JOIN_PLUGIN,
        event.group_id,
        event.user_id,
        event.get_plaintext(),
        event.time,
    ):
        return
    count = GAME.join(
        event.group_id,
        event.user_id,
        now=time.monotonic(),
        max_entries=config.max_entries_per_user,
    )
    if count:
        await join_matcher.send(render_join_text(count=count, total=config.max_entries_per_user))
    if count == config.max_entries_per_user:
        await settle_game(bot, event.self_id, event.group_id, force=True)


async def settle_after_window(bot: Bot, bot_id: int, group_id: int, window_sec: int) -> None:
    try:
        await asyncio.sleep(window_sec)
        await settle_game(bot, bot_id, group_id)
    finally:
        _settle_tasks.pop(group_id, None)


async def settle_game(bot: Bot, bot_id: int, group_id: int, *, force: bool = False) -> None:
    async with _settle_lock:
        if not await try_claim_group_message_once(
            _SETTLE_PLUGIN,
            group_id,
            bot_id,
            "bull_rush_settle",
            int(time.time()),
        ):
            return
        result = GAME.settle(
            group_id,
            drunk=await _is_bot_drunk(bot_id, group_id),
            now=time.monotonic(),
            force=force,
        )
        if result is None:
            return
        if result.no_participant:
            logger.info(
                format_plugin_event(
                    "bull_rush_settle",
                    f"Bot [{bot_id}] settled an empty bull rush in group [{group_id}]",
                )
            )
            await bot.call_api("send_group_msg", group_id=group_id, message="无人应战，冲击结束。")
            return
        logger.info(
            format_plugin_event(
                "bull_rush_settle",
                f"Bot [{bot_id}] settled a bull rush in group [{group_id}], attacks [{len(result.attacks)}]",
            )
        )
        for count, attack in enumerate(result.attacks, start=1):
            await send_attack(bot, bot_id, group_id, attack.user_id, attack.effect, count, len(result.attacks))


async def _is_bot_drunk(bot_id: int, group_id: int) -> bool:
    from pallas.api.config import BotConfig

    try:
        return await BotConfig(bot_id, group_id).drunkenness() > 0
    except Exception as e:
        logger.debug("bull_rush: drunkenness check failed bot={} group={}: {}", bot_id, group_id, e)
        return False


async def send_attack(
    bot: Bot, bot_id: int, group_id: int, user_id: int, effect: RushEffect, count: int, total: int
) -> None:
    text = render_attack_text(RushAttack(user_id=user_id, effect=effect), count=count, total=total)
    await bot.call_api(
        "send_group_msg",
        group_id=group_id,
        message=MessageSegment.at(user_id) + text.removeprefix(f"@{user_id}"),
    )
    if effect is not RushEffect.ORIGINIUM:
        return
    config = get_config()
    if config.max_ban_sec <= 0 or user_id == bot_id:
        return
    try:
        bot_info = await bot.call_api("get_group_member_info", group_id=group_id, user_id=bot_id, no_cache=True)
        target_info = await bot.call_api("get_group_member_info", group_id=group_id, user_id=user_id, no_cache=True)
        if bot_info.get("role") not in {"admin", "owner"} or target_info.get("role") in {"admin", "owner"}:
            return
        await bot.call_api(
            "set_group_ban",
            group_id=group_id,
            user_id=user_id,
            duration=random.randint(1, config.max_ban_sec),
        )
    except ActionFailed as exc:
        logger.info("bull_rush: source art effect skipped group={} user={}: {}", group_id, user_id, exc)
