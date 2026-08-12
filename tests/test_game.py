from game import BullRushGame, RushEffect


def test_settlement_picks_one_unique_participant_when_sober():
    game = BullRushGame(rng_seed=7)

    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)
    assert game.join(group_id=1, user_id=10, now=101.0) == 1
    assert game.join(group_id=1, user_id=20, now=102.0)
    assert game.join(group_id=1, user_id=10, now=103.0) == 2

    result = game.settle(group_id=1, drunk=False, now=115.0)

    assert result is not None
    assert len(result.attacks) == 1
    assert result.attacks[0].user_id in {10, 20}
    assert result.attacks[0].effect in set(RushEffect)
    assert game.settle(group_id=1, drunk=False, now=115.0) is None


def test_drunk_settlement_does_not_repeat_targets():
    game = BullRushGame(rng_seed=3)
    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)
    for user_id in (10, 20, 30, 40):
        assert game.join(group_id=1, user_id=user_id, now=101.0) == 1

    result = game.settle(group_id=1, drunk=True, now=115.0)

    assert result is not None
    assert 2 <= len(result.attacks) <= 4
    assert len({attack.user_id for attack in result.attacks}) == len(result.attacks)


def test_join_caps_each_user_at_three_entries():
    game = BullRushGame(rng_seed=1)
    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)
    assert [game.join(group_id=1, user_id=10, now=101.0) for _ in range(4)] == [1, 2, 3, 0]


def test_full_entries_force_immediate_settlement():
    game = BullRushGame(rng_seed=1)
    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)
    assert [game.join(group_id=1, user_id=10, now=101.0) for _ in range(3)] == [1, 2, 3]

    result = game.settle(group_id=1, drunk=False, now=101.0, force=True)

    assert result is not None
    assert len(result.attacks) == 1
    assert game.settle(group_id=1, drunk=False, now=115.0) is None


def test_open_respects_the_group_cooldown_after_settlement():
    game = BullRushGame(rng_seed=1)
    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)

    result = game.settle(group_id=1, drunk=False, now=115.0)
    assert result is not None
    assert result.no_participant is True
    assert not game.open(group_id=1, now=115.0, window_sec=15, cooldown_sec=30)
    assert game.open(group_id=1, now=130.0, window_sec=15, cooldown_sec=30)


def test_empty_session_settles_as_no_participant():
    game = BullRushGame(rng_seed=1)
    assert game.open(group_id=1, now=100.0, window_sec=15, cooldown_sec=30)

    result = game.settle(group_id=1, drunk=False, now=115.0)

    assert result is not None
    assert result.attacks == ()
    assert result.no_participant is True
