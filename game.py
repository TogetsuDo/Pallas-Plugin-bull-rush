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
    no_participant: bool = False


@dataclass
class RushSession:
    deadline: float
    tickets: dict[int, int]


class BullRushGame:
    def __init__(self, *, rng_seed: int | None = None) -> None:
        self._random = random.Random(rng_seed)
        self._sessions: dict[int, RushSession] = {}
        self._cooldown_until: dict[int, float] = {}

    def open(self, group_id: int, *, now: float, window_sec: int, cooldown_sec: int) -> bool:
        if group_id in self._sessions or now < self._cooldown_until.get(group_id, 0):
            return False
        self._sessions[group_id] = RushSession(deadline=now + window_sec, tickets={})
        self._cooldown_until[group_id] = now + cooldown_sec
        return True

    def join(self, group_id: int, user_id: int, *, now: float, max_entries: int = 3) -> int:
        session = self._sessions.get(group_id)
        if session is None or now >= session.deadline:
            return 0
        current = session.tickets.get(user_id, 0)
        if current >= max_entries:
            return 0
        session.tickets[user_id] = current + 1
        return current + 1

    def settle(self, group_id: int, *, drunk: bool, now: float, force: bool = False) -> RushResult | None:
        session = self._sessions.get(group_id)
        if session is None or (now < session.deadline and not force):
            return None
        del self._sessions[group_id]
        if not session.tickets:
            return RushResult(attacks=(), no_participant=True)

        attack_count = 1 if not drunk else min(len(session.tickets), self._random.randint(2, 4))
        tickets = dict(session.tickets)
        targets = []
        for _ in range(attack_count):
            target = self._random.choices(list(tickets), weights=list(tickets.values()), k=1)[0]
            targets.append(target)
            del tickets[target]
        attacks = tuple(RushAttack(user_id=target, effect=self._random.choice(tuple(RushEffect))) for target in targets)
        return RushResult(attacks=attacks)
