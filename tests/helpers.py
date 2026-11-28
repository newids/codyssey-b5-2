"""테스트 공용 도우미: 1분씩 증가하는 가짜 시계와 저장소/세션 생성기."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Callable

from mini_git.commands import Session
from mini_git.repository import Repository

BASE_TIME = datetime(2024, 1, 15, 9, 0, 0)


def fake_clock(step_minutes: int = 1) -> Callable[[], datetime]:
    """호출할 때마다 BASE_TIME부터 step_minutes씩 증가한 시각을 돌려준다."""
    state = {"n": 0}

    def tick() -> datetime:
        value = BASE_TIME + timedelta(minutes=state["n"] * step_minutes)
        state["n"] += 1
        return value

    return tick


def new_repo(user: str = "Alice") -> Repository:
    return Repository(user, clock=fake_clock())


def new_session() -> Session:
    return Session(clock=fake_clock())
