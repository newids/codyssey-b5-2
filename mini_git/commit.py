"""커밋 노드와 커밋 hash 생성기.

커밋은 한 번 만들어지면 바뀌지 않는다(frozen dataclass).
부모는 항상 이미 존재하는 커밋이므로 그래프에 사이클이 생길 수 없다.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime

HASH_LENGTH = 7
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass(frozen=True)
class Commit:
    """커밋 그래프의 노드 하나.

    Attributes:
        hash: 세션 내 유일한 식별자.
        message: 커밋 메시지.
        author: 작성자.
        timestamp: 생성 시각.
        parents: 부모 커밋 hash. 0개(루트), 1개(일반), 2개(merge).
        seq: 생성 순번. 같은 초에 만든 커밋의 동률 처리 기준.
        branch: 생성 당시 브랜치 이름(LOG 표시용).
    """

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]
    seq: int
    branch: str

    def short_time(self) -> str:
        """`YYYY-MM-DD HH:MM:SS` 형식의 시각 문자열."""
        return self.timestamp.strftime(TIMESTAMP_FORMAT)


def make_hash(seq: int, author: str, message: str, existing: dict[str, Commit]) -> str:
    """생성 순번(seq)을 섞은 SHA-1의 앞 7자리를 hash로 쓴다.

    - seq는 세션 안에서 매번 달라지므로 같은 메시지로 두 번 커밋해도 hash가 다르다.
    - 시각을 넣지 않아 같은 명령을 다시 실행하면 같은 hash가 나온다(재현성).
    - 앞 7자리가 이미 쓰였다면 길이를 1씩 늘려 중복을 막는다(충돌 방지).

    시간복잡도: 평균 O(1) (dict 멤버십 검사)
    """
    digest = hashlib.sha1(f"{seq}|{author}|{message}".encode("utf-8")).hexdigest()
    length = HASH_LENGTH
    while digest[:length] in existing:
        length += 1
    return digest[:length]
