"""저장소: 커밋 저장소(해시맵) + 브랜치 + HEAD + 현재 사용자 + 역색인.

책임 분리
- commits   : dict[hash, Commit]  커밋 저장소, hash로 평균 O(1) 조회
- branches  : dict[name, hash|None]  브랜치는 커밋을 가리키는 이름표
- head      : str  현재 브랜치 '이름' (HEAD → branch → commit)
- user      : str  새 커밋의 author
- keyword_index / author_index : 커밋 생성 시점에 즉시 갱신되는 역색인
알고리즘(탐색·정렬)은 graph.py / sorting.py에 있고, 여기서는 호출만 한다.
"""

from __future__ import annotations

from datetime import datetime
from typing import Callable

from mini_git import graph
from mini_git.commit import Commit, make_hash
from mini_git.inverted_index import InvertedIndex, intersect, normalize_author, tokenize
from mini_git.sorting import merge_sort

DEFAULT_BRANCH = "main"
Clock = Callable[[], datetime]

SORT_KEYS: dict[str, Callable[[Commit], tuple]] = {
    # 동률 규칙: date → 생성 순번, author → 시간 → 생성 순번
    "date": lambda c: (c.timestamp, c.seq),
    "author": lambda c: (c.author.lower(), c.timestamp, c.seq),
}


class RepoError(Exception):
    """사용자에게 그대로 보여 줄 수 있는 저장소 오류."""


class Repository:
    """메모리 위에서 동작하는 Mini Git 저장소."""

    def __init__(self, user: str, clock: Clock = datetime.now) -> None:
        """INIT: main 브랜치(아직 커밋 없음)를 만들고 HEAD와 현재 사용자를 설정한다.

        clock을 주입할 수 있게 해 테스트에서 timestamp를 고정한다.
        """
        self.user = user
        self.commits: dict[str, Commit] = {}
        self.branches: dict[str, str | None] = {DEFAULT_BRANCH: None}
        self.head: str = DEFAULT_BRANCH
        self.keyword_index = InvertedIndex()
        self.author_index = InvertedIndex()
        self._clock = clock
        self._seq = 0

    # ---------- 조회 ----------
    @property
    def head_commit(self) -> str | None:
        """HEAD가 가리키는 브랜치의 현재 커밋 hash."""
        return self.branches[self.head]

    def get_commit(self, commit_hash: str) -> Commit:
        """hash로 커밋 조회(16진수라 대소문자 무시). 없으면 `Unknown commit: <hash>`."""
        commit = self.commits.get(commit_hash.lower())
        if commit is None:
            raise RepoError(f"Unknown commit: {commit_hash}")
        return commit

    # ---------- 브랜치 ----------
    def create_branch(self, name: str) -> None:
        """BRANCH: 현재 HEAD 커밋을 가리키는 새 브랜치. O(1)"""
        if name in self.branches:
            raise RepoError(f"Branch already exists: {name}")
        self.branches[name] = self.head_commit

    def switch(self, name: str) -> None:
        """SWITCH: HEAD를 지정한 브랜치로 옮긴다. O(1)"""
        if name not in self.branches:
            raise RepoError(f"Unknown branch: {name}")
        self.head = name

    def set_user(self, user: str) -> None:
        """(확장) 저장소를 유지한 채 현재 작성자만 바꾼다."""
        self.user = user

    # ---------- 커밋 ----------
    def commit(self, message: str) -> Commit:
        """COMMIT: 현재 HEAD를 부모로 하는 새 커밋. 생성 즉시 역색인을 갱신한다."""
        parent = self.head_commit
        parents = () if parent is None else (parent,)
        return self._add_commit(message, parents)

    def merge(self, branch: str) -> Commit | None:
        """(보너스) MERGE: 현재 HEAD와 대상 브랜치 HEAD를 부모로 하는 merge 커밋.

        대상이 현재 커밋의 조상(또는 같은 커밋)이면 합칠 것이 없으므로 None.
        """
        if branch not in self.branches:
            raise RepoError(f"Unknown branch: {branch}")
        if branch == self.head:
            raise RepoError("Cannot merge a branch into itself")
        ours, theirs = self.head_commit, self.branches[branch]
        if theirs is None or (ours is not None and graph.is_ancestor(self.commits, theirs, ours)):
            return None
        if ours is None:
            raise RepoError("Cannot merge into a branch with no commits")
        message = f"Merge branch '{branch}' into {self.head}"
        return self._add_commit(message, (ours, theirs))

    def _add_commit(self, message: str, parents: tuple[str, ...]) -> Commit:
        commit_hash = make_hash(self._seq, self.user, message, self.commits)
        new_commit = Commit(
            hash=commit_hash,
            message=message,
            author=self.user,
            timestamp=self._clock(),
            parents=parents,
            seq=self._seq,
            branch=self.head,
        )
        self.commits[commit_hash] = new_commit
        self.branches[self.head] = commit_hash
        self._seq += 1
        self._index(new_commit)
        return new_commit

    def _index(self, commit: Commit) -> None:
        """역색인 갱신 시점 = 커밋 생성 직후(쓰기 시 색인). O(토큰 수)"""
        for token in tokenize(commit.message):
            self.keyword_index.add(token, commit.hash)
        self.author_index.add(normalize_author(commit.author), commit.hash)

    # ---------- 로그 / 탐색 ----------
    def log(self) -> list[Commit]:
        """LOG: 위상 정렬 순서(부모가 먼저)."""
        return [self.commits[h] for h in graph.topological_order(self.commits)]

    def sorted_log(self, sort_by: str) -> list[Commit]:
        """LOG --sort-by=date|author: 직접 구현한 안정 병합 정렬."""
        key = SORT_KEYS.get(sort_by)
        if key is None:
            raise RepoError("Invalid args")
        return merge_sort(list(self.commits.values()), key)

    def path(self, start: str, goal: str) -> list[str] | None:
        """PATH: 무방향 최단 경로(사전순 최소). 없으면 None."""
        start_hash = self.get_commit(start).hash
        goal_hash = self.get_commit(goal).hash
        return graph.shortest_path(self.commits, start_hash, goal_hash)

    def ancestors(self, commit_hash: str) -> list[Commit]:
        """ANCESTORS: 도달 가능한 모든 조상(가까운 순)."""
        start_hash = self.get_commit(commit_hash).hash
        return [self.commits[h] for h in graph.ancestors(self.commits, start_hash)]

    # ---------- 검색 ----------
    def search_keyword(self, query: str) -> list[Commit]:
        """SEARCH <keyword>: 역색인 조회. 여러 단어면 각 목록의 교집합(AND)."""
        terms = tokenize(query)
        hashes = intersect([self.keyword_index.lookup(t) for t in terms])
        return [self.commits[h] for h in hashes]

    def search_author(self, author: str) -> list[Commit]:
        """SEARCH --author=<name>: 역색인 조회(대소문자 무시)."""
        return [self.commits[h] for h in self.author_index.lookup(normalize_author(author))]
