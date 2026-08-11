from __future__ import annotations

import asyncio
import random
import time

from nonebot import logger, on_message
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message, MessageSegment
from nonebot.exception import ActionFailed
from nonebot.rule import Rule

from pallas.api.config import BotConfig
from pallas.api.logging import format_plugin_event
from pallas.api.perm import group_message_permission_for_command

try:
    from .config import get_config
    from .game import BullRushGame, RushAttack, RushEffect
    from .texts import OPENING_TEXT, render_attack_text, render_join_text, resized_opening_image
except ImportError:
    from config import get_config
    from game import BullRushGame, RushAttack, RushEffect
    from texts import OPENING_TEXT, render_attack_text, render_join_text, resized_opening_image

GAME = BullRushGame()


async def is_bull_rush_start(event: GroupMessageEvent) -> bool:
    return event.get_plaintext().strip() == "牛牛冲击"


async def is_bull_rush_join(event: GroupMessageEvent) -> bool:
    return event.get_plaintext().strip() == "牛牛不要"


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
    asyncio.create_task(settle_after_window(bot, event.self_id, event.group_id, config.window_sec))


@join_matcher.handle()
async def handle_join(bot: Bot, event: GroupMessageEvent) -> None:
    config = get_config()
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
    await asyncio.sleep(window_sec)
    await settle_game(bot, bot_id, group_id)


async def settle_game(bot: Bot, bot_id: int, group_id: int, *, force: bool = False) -> None:
    result = GAME.settle(
        group_id,
        drunk=await BotConfig(bot_id, group_id).drunkenness() > 0,
        now=time.monotonic(),
        force=force,
    )
    if result is None:
        return
    logger.info(
        format_plugin_event(
            "bull_rush_settle",
            f"Bot [{bot_id}] settled a bull rush in group [{group_id}], attacks [{len(result.attacks)}]",
        )
    )
    for count, attack in enumerate(result.attacks, start=1):
        await send_attack(bot, bot_id, group_id, attack.user_id, attack.effect, count, len(result.attacks))


async def send_attack(
    bot: Bot, bot_id: int, group_id: int, user_id: int, effect: RushEffect, count: int, total: int
) -> None:
    text = render_attack_text(RushAttack(user_id=user_id, effect=effect), count=count, total=total)
    await bot.call_api("send_group_msg", group_id=group_id, message=MessageSegment.at(user_id) + text.removeprefix(f"@{user_id}"))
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
        await bot.call_api("set_group_ban", group_id=group_id, user_id=user_id, duration=random.randint(1, config.max_ban_sec))
    except ActionFailed as exc:
        logger.info("bull_rush: source art effect skipped group={} user={}: {}", group_id, user_id, exc)
