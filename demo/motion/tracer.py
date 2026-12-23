"""Mini Git 엔진을 실행하면서 자료구조가 바뀌는 과정을 단계(step)로 기록한다.

엔진 코드는 고치지 않는다. `patched_engine` 안에서만 힙, 큐, BFS, 병합 함수를 기록용으로 바꿔 끼우고
끝나면 원래대로 돌려놓는다. 기록용 함수도 계산은 모두 원래 함수에 맡긴다.
"""

from __future__ import annotations

from collections import deque
from contextlib import contextmanager

from mini_git import commands, graph, sorting
from mini_git.commit import Commit
from mini_git.inverted_index import normalize_author, tokenize
from mini_git.min_heap import MinHeap
from mini_git.repository import Repository

import explain


class Tracer:
    """실행 중인 명령 하나의 단계를 모은다. 저장소 상태는 매 단계 새 dict로 복사한다."""

    def __init__(self) -> None:
        self.repo: TracedRepository | None = None
        self.repo_count = 0
        self.begin("", brief=False, index=False)

    def begin(self, line: str, *, brief: bool, index: bool) -> None:
        self.line, self.brief, self.index = line, brief, index
        self.steps: list[dict] = []
        self.heap_events: list[dict] = []
        self.bfs_events: list[dict] = []
        self.merges: list[tuple] = []
        self.dist: dict[str, int] = {}

    def state(self, scene="graph", shown=(), branches=None, hidden=None, hot=None, edges=(), badge=None) -> dict:
        """화면을 그리는 데 필요한 전부. hidden은 아직 화면에 나오면 안 되는 커밋이다."""
        repo = self.repo
        commits = [] if repo is None else [
            {"h": c.hash, "m": c.message, "a": c.author, "t": c.short_time(), "p": list(c.parents), "b": c.branch}
            for c in repo.commits.values() if c.hash != hidden]
        refs = {} if repo is None else (branches or repo.branches)
        return {"scene": scene, "repo": self.repo_count, "commits": commits,
                "br": [[name, tip] for name, tip in refs.items()],
                "head": repo and repo.head, "user": repo and repo.user,
                "panes": list(shown), "hot": dict(hot or {}),
                "edges": [list(e) for e in edges], "badge": badge}

    def step(self, op, cap, why, src, at, key=None, ms=None, show=False, **state) -> None:
        """cap: 지금 일어나는 일, why: 쉬운 설명, at: 주목할 곳 [(영역, 이름표), ...]."""
        extra = {name: value for name, value in (("k", key), ("ms", ms), ("show", show)) if value}
        self.steps.append({"op": op, "cap": cap, "why": why, "src": src,
                           "at": [list(area) for area in at], "s": self.state(**state), **extra})


# ---------------------------------------------------------------------------
# 엔진에 끼워 넣는 기록용 부품
# ---------------------------------------------------------------------------
class TracedHeap(MinHeap):
    """꺼낸 커밋 하나와 그 결과로 새로 준비된 커밋들을 묶어 한 사건으로 남긴다."""

    def __init__(self, tracer: Tracer) -> None:
        super().__init__()
        self._events = tracer.heap_events
        self._events.append({"pop": None, "push": [], "heap": []})

    def push(self, priority, value) -> None:
        super().push(priority, value)
        self._events[-1]["push"].append(value)
        self._events[-1]["heap"] = [v for _, v in self._items]

    def pop(self) -> str:
        value = super().pop()
        self._events.append({"pop": value, "push": [], "heap": [v for _, v in self._items]})
        return value


class TracedQueue(deque):
    """BFS 큐. 꺼낸 노드 하나와 그때 새로 발견한 노드들을 묶어 한 사건으로 남긴다."""

    def __init__(self, tracer: Tracer) -> None:
        super().__init__()
        self._events = tracer.bfs_events
        self._events.append({"cur": None, "new": [], "queue": []})

    def append(self, value) -> None:
        super().append(value)
        self._events[-1]["new"].append(value)
        self._events[-1]["queue"] = list(self)

    def popleft(self):
        value = super().popleft()
        self._events.append({"cur": value, "new": [], "queue": list(self)})
        return value


class TracedRepository(Repository):
    """명령마다 원래 메서드를 실행하고, 앞뒤 상태로 단계를 남기는 저장소."""

    def __init__(self, tracer: Tracer, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._tracer = tracer
        self._before: dict[str, str | None] = {}
        tracer.repo = self
        tracer.repo_count += 1

    def _add_commit(self, message, parents):
        self._before = dict(self.branches)
        if len(parents) > 1:
            explain.merge_check(self._tracer, *parents)
        return super()._add_commit(message, parents)

    def _index(self, commit: Commit) -> None:
        t = self._tracer
        if t.brief or len(commit.parents) > 1:
            explain.commit_brief(t, commit)
            super()._index(commit)
        else:
            explain.commit_node(t, commit, self._before)
            super()._index(commit)
        if t.index or not t.brief and len(commit.parents) < 2:
            explain.commit_index(t, commit)

    def merge(self, branch):
        ours, theirs = self.head_commit, self.branches.get(branch)
        created = super().merge(branch)
        if created is None and theirs is not None:
            explain.merge_check(self._tracer, ours, theirs)
        return created

    def log(self):
        result = super().log()
        if not self._tracer.brief:
            explain.log_steps(self._tracer)
        return result

    def sorted_log(self, sort_by):
        source = list(self.commits.values())
        result = super().sorted_log(sort_by)
        if not self._tracer.brief:
            explain.sort_steps(self._tracer, sort_by, source)
        return result

    def path(self, start, goal):
        route = super().path(start, goal)
        explain.path_steps(self._tracer, start.lower(), goal.lower(), route)
        return route

    def ancestors(self, commit_hash):
        result = super().ancestors(commit_hash)
        if not self._tracer.brief:
            explain.bfs_steps(self._tracer, commit_hash.lower(), "ancestors")
        return result

    def search_keyword(self, query):
        result = super().search_keyword(query)
        explain.search_steps(self._tracer, "kw", tokenize(query), query, result)
        return result

    def search_author(self, author):
        result = super().search_author(author)
        explain.search_steps(self._tracer, "au", [normalize_author(author)], author, result)
        return result


@contextmanager
def patched_engine(tracer: Tracer, bench_rows):
    """엔진 모듈의 이름을 기록용으로 바꿨다가, 예외가 나도 원래대로 돌려놓는다."""
    bfs, merge = graph.bfs_distances, sorting._merge

    def traced_bfs(sources, neighbors):
        tracer.bfs_events = []
        tracer.dist = bfs(sources, neighbors)
        return tracer.dist

    def traced_merge(left, right, key_of):
        merged = merge(left, right, key_of)
        tracer.merges.append((list(left), list(right), list(merged)))
        return merged

    swaps = [
        (graph, "MinHeap", lambda: TracedHeap(tracer)),
        (graph, "deque", lambda: TracedQueue(tracer)),
        (graph, "bfs_distances", traced_bfs),
        (sorting, "_merge", traced_merge),
        (commands, "Repository", lambda *a, **kw: TracedRepository(tracer, *a, **kw)),
        (commands, "run_benchmark", lambda: list(bench_rows)),
    ]
    originals = [(module, name, getattr(module, name)) for module, name, _ in swaps]
    try:
        for module, name, replacement in swaps:
            setattr(module, name, replacement)
        yield
    finally:
        for module, name, original in originals:
            setattr(module, name, original)
