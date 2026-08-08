from __future__ import annotations

import random
from dataclasses import dataclass
from enum import StrEnum


class RushEffect(StrEnum):
    HORN = "horn"
    ORIGINIUM = "originium"
    MISS = "miss"
    POSSESS = "possess"


@dataclass(frozen=True)
class RushAttack:
    user_id: int
    effect: RushEffect


@dataclass(frozen=True)
class RushResult:
    attacks: tuple[RushAttack, ...]


@dataclass
class RushSession:
    deadline: float
    participants: list[int]


class BullRushGame:
    def __init__(self, *, rng_seed: int | None = None) -> None:
        self._random = random.Random(rng_seed)
        self._sessions: dict[int, RushSession] = {}
        self._cooldown_until: dict[int, float] = {}

    def open(self, group_id: int, *, now: float, window_sec: int, cooldown_sec: int) -> bool:
        if group_id in self._sessions or now < self._cooldown_until.get(group_id, 0):
            return False
        self._sessions[group_id] = RushSession(deadline=now + window_sec, participants=[])
        self._cooldown_until[group_id] = now + cooldown_sec
        return True

    def join(self, group_id: int, user_id: int, *, now: float) -> bool:
        session = self._sessions.get(group_id)
        if session is None or now >= session.deadline or user_id in session.participants:
            return False
        session.participants.append(user_id)
        return True

    def settle(self, group_id: int, *, drunk: bool, now: float) -> RushResult | None:
        session = self._sessions.get(group_id)
        if session is None or now < session.deadline:
            return None
        del self._sessions[group_id]
        if not session.participants:
            return None

        attack_count = 1 if not drunk else min(len(session.participants), self._random.randint(2, 4))
        targets = self._random.sample(session.participants, k=attack_count)
        attacks = tuple(RushAttack(user_id=target, effect=self._random.choice(tuple(RushEffect))) for target in targets)
        return RushResult(attacks=attacks)
