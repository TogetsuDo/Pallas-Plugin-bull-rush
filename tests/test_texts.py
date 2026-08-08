from io import BytesIO

from PIL import Image

from game import RushAttack, RushEffect
from texts import OPENING_TEXT, render_attack_text, render_join_text, resized_opening_image


def test_opening_text_is_the_approved_line():
    assert OPENING_TEXT == "？！这些就是敌人吗，博士。被我击中的人将会受到惩罚，现在逃跑已经来不及了！"


def test_miss_reuses_the_roulette_text_pool():
    assert render_attack_text(RushAttack(user_id=42, effect=RushEffect.MISS), count=1, total=1) == "无需退路。"


def test_join_text_rotates_the_roulette_text_pool():
    assert render_join_text(count=1, total=3) == "无需退路。( 1 / 3 )"
    assert render_join_text(count=2, total=3) == "英雄们啊，为这最强大的信念，请站在我们这边。( 2 / 3 )"
    assert render_join_text(count=3, total=3) == "颤抖吧，在真正的勇敢面前。( 3 / 3 )"


def test_opening_image_is_downscaled_before_delivery():
    image_data = resized_opening_image(max_side=160)

    with Image.open(BytesIO(image_data)) as image:
        assert image.format == "PNG"
        assert max(image.size) <= 160
