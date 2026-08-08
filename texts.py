from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image

try:
    from .game import RushAttack, RushEffect
except ImportError:
    from game import RushAttack, RushEffect

OPENING_TEXT = "？！这些就是敌人吗，博士。被我击中的人将会受到惩罚，现在逃跑已经来不及了！"
MISS_TEXTS = (
    "无需退路。",
    "英雄们啊，为这最强大的信念，请站在我们这边。",
    "颤抖吧，在真正的勇敢面前。",
    "哭嚎吧，为你们不堪一击的信念。",
    "现在可没有后悔的余地了。",
    "你将在此跪拜。",
)
OPENING_IMAGE = Path(__file__).parent / "assets" / "bull-rush.png"


def render_join_text(*, count: int, total: int) -> str:
    return f"{MISS_TEXTS[(count - 1) % len(MISS_TEXTS)]}( {count} / {total} )"


def render_attack_text(attack: RushAttack, *, count: int, total: int) -> str:
    if attack.effect is RushEffect.MISS:
        return MISS_TEXTS[(count - 1) % len(MISS_TEXTS)]
    if attack.effect is RushEffect.HORN:
        return f"@{attack.user_id}，接下这一击吧，勇士！"
    if attack.effect is RushEffect.ORIGINIUM:
        return f"@{attack.user_id}，源石的光芒将令你暂时沉默。"
    return f"@{attack.user_id}，你的英姿令人赞叹，便借来一用吧。"


def resized_opening_image(*, max_side: int) -> bytes:
    with Image.open(OPENING_IMAGE) as image:
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        output = BytesIO()
        image.save(output, format="PNG", optimize=True)
        return output.getvalue()
