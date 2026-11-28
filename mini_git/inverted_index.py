"""역색인(Inverted Index): term → commit hash 목록.

커밋을 만들 때 한 번 색인해 두면, 검색 시 전체 커밋을 순회하지 않고
해시맵 조회 한 번으로 후보 목록을 바로 얻는다.
"""

from __future__ import annotations


def tokenize(message: str) -> list[str]:
    """요구사항의 최소 키워드 추출 기준: 공백 split + lower 정규화."""
    return [token.lower() for token in message.split()]


def normalize_author(author: str) -> str:
    """작성자 색인 키. 대소문자를 구분하지 않도록 소문자로 맞춘다."""
    return author.strip().lower()


class InvertedIndex:
    """term → commit hash 목록(생성 순서 유지).

    - add: 평균 O(1)
    - lookup: 평균 O(1) + 결과 복사 O(k)
    """

    def __init__(self) -> None:
        self._postings: dict[str, list[str]] = {}

    def add(self, term: str, commit_hash: str) -> None:
        """term 목록 끝에 hash를 추가한다.

        한 커밋의 토큰은 연달아 추가되므로 마지막 원소만 확인해도
        "fix fix bug" 같은 반복 단어의 중복 등록을 막을 수 있다.
        """
        bucket = self._postings.setdefault(term, [])
        if not bucket or bucket[-1] != commit_hash:
            bucket.append(commit_hash)

    def lookup(self, term: str) -> list[str]:
        """term에 해당하는 hash 목록의 복사본(내부 상태 보호). 없으면 빈 목록."""
        return list(self._postings.get(term, []))

    def __len__(self) -> int:
        return len(self._postings)


def intersect(lists: list[list[str]]) -> list[str]:
    """여러 posting 목록의 교집합. 첫 목록의 순서(생성 순서)를 유지한다.

    여러 단어 검색(SEARCH "login feature")에 사용한다. O(전체 길이 합)
    """
    if not lists:
        return []
    others = [set(items) for items in lists[1:]]
    return [h for h in lists[0] if all(h in other for other in others)]
