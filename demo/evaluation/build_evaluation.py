"""평가 답변 영상 생성기.

    python3 demo/evaluation/build_evaluation.py     # stage.html(녹화할 화면)과 index.html(플레이어)을 다시 만든다
    python3 demo/evaluation/render_evaluation.py    # stage.html 을 evaluation.mp4 로 녹화한다

화면에 나오는 hash, 출력, 경로, 색인, 횟수는 모두 실제 엔진을 실행해 얻고, 코드는 소스에서 그대로 인용한다.
bench의 실행 시간만 시연 재생기와 같은 측정값(scenario.BENCH_ROWS)을 쓴다. 그리기 도구는 demo/video의 것을 함께 쓴다.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(os.path.dirname(HERE), "video")
for folder in (VIDEO, HERE):
    if folder not in sys.path:
        sys.path.insert(0, folder)

import answers  # noqa: E402
import build_film as film  # noqa: E402
from mini_git import graph  # noqa: E402
from mini_git.commit import Commit, make_hash  # noqa: E402
from mini_git.sorting import merge_sort  # noqa: E402

SHARED = ("kit.js", "motion.js")
CODE = ("frame.js", "part1.js", "part2.js", "part3.js", "part4.js", "stage.js")
RELEASE = ('init "Alice"', 'commit "Initial commit"', "branch feature", "switch feature", 'commit "Add login feature"',
           'commit "Add login test"', "switch main", 'commit "Add payment feature"', "merge feature", 'commit "Release v1"')
ROOTS = ('init "Alice"', "branch orphan", 'commit "A on main"', "switch orphan", 'commit "B on orphan"')
MIXED = ('init "Alice"', 'commit "Initial commit"', "branch feature", "switch feature", 'user "Carol"', 'commit "Add search"',
         "switch main", 'user "Bob"', 'commit "Fix parser"', 'user "Alice"', 'commit "Add tests"')
BY_AUTHOR = film.SORT_KEYS["author"]
SMALL, LARGE, SCANNED = 100, 1000, 200


def init_data() -> dict:
    session, ran = film.run_session(('init "Alice"', "status"))
    repo = session.repo
    return {"ran": ran, "branches": repo.branches, "head": repo.head, "user": repo.user}


def branch_steps() -> list[dict]:
    """명령을 하나 실행할 때마다 브랜치와 HEAD가 어디를 가리키는지."""
    session, _ = film.run_session(('init "Alice"',))
    rows = []
    for line in ('commit "Initial commit"', "branch feature", "switch feature", 'commit "Add login feature"'):
        film.execute(session, line)
        rows.append({"line": line, "branches": dict(session.repo.branches), "head": session.repo.head})
    return rows


def path_data() -> dict:
    def ask(lines, start, goal):
        session, _ = film.run_session(lines)
        hashes = list(session.repo.commits)
        line = f"path {hashes[start]} {hashes[goal]}"
        return {"line": line, "out": film.execute(session, line), "ends": [hashes[start], hashes[goal]]}

    release, _ = film.run_session(RELEASE)
    commits = release.repo.commits
    hashes = list(commits)
    around = {h: c for h, c in commits.items() if len(c.parents) < 2 and c.message != "Release v1"}
    return {"short": ask(RELEASE, 2, 3), "around": graph.shortest_path(around, hashes[2], hashes[3]),
            "tie": ask((*film.BASIC, "merge feature"), 0, 3), "none": ask(ROOTS, 0, 1)}


def ancestor_data(session) -> dict:
    last = list(session.repo.commits)[-1]
    return {"line": f"ancestors {last}", "found": [c.hash for c in session.repo.ancestors(last)]}


def query_data(session) -> list[dict]:
    repo = session.repo
    return [{"line": 'search "LOGIN"', "hits": [c.hash for c in repo.search_keyword("LOGIN")]},
            {"line": "search --author=Bob", "hits": [c.hash for c in repo.search_author("Bob")]},
            {"line": "log --sort-by=date", "order": [c.hash for c in repo.sorted_log("date")]},
            {"line": "log --sort-by=author", "order": [c.hash for c in repo.sorted_log("author")]}]


def hash_data() -> dict:
    """두 번째 커밋의 hash와, 앞 7자리를 일부러 차지해 둔 경우의 hash."""
    seq, author, message = 1, "Alice", "Add login feature"
    source = f"{seq}|{author}|{message}"
    plain = make_hash(seq, author, message, {})
    same, _ = film.run_session(('init "Alice"', *['commit "same"'] * SCANNED))
    return {"source": source, "digest": hashlib.sha1(source.encode()).hexdigest(), "hash": plain,
            "longer": make_hash(seq, author, message, {plain: None}), "made": SCANNED, "unique": len(same.repo.commits)}


def index_data() -> dict:
    session, _ = film.run_session(('init "Alice"', 'commit "Add login feature"'))
    repeated, _ = film.run_session(('init "Alice"', 'commit "fix fix bug"'))
    code = [line for name, first, last in (("_add_commit", "self.commits[", "self._index("), ("_index", "for token", "self.author_index"))
            for line in quote("repository.py", first, last, after=f"def {name}(")]
    return {"message": "Add login feature", "author": "Alice", "code": code,
            "words": [[w, session.repo.keyword_index.lookup(w)] for w in ("add", "login", "feature")],
            "writer": ["alice", session.repo.author_index.lookup("alice")],
            "repeat": [[w, repeated.repo.keyword_index.lookup(w)] for w in ("fix", "bug")]}


def quote(file, first, last, after="") -> list[str]:
    """소스에서 after 다음에 처음 나오는 first 줄부터 last 줄까지 그대로 인용한다. 공통 들여쓰기만 뺀다."""
    lines = film.read_source(file).splitlines()
    begin = next(i for i, line in enumerate(lines) if after in line)
    start = next(i for i in range(begin, len(lines)) if lines[i].strip().startswith(first))
    end = next(i for i in range(start, len(lines)) if lines[i].strip().startswith(last))
    margin = len(lines[start]) - len(lines[start].lstrip())
    return [line[margin:] for line in lines[start:end + 1]]


def cycle_error() -> str:
    """서로를 부모로 둔 커밋 세 개를 일부러 만들어 위상 정렬에 넣는다."""
    def fake(name, parent, seq):
        return Commit(name, name, "Alice", film.START_TIME, (parent,), seq, "main")

    try:
        graph.topological_order({"A": fake("A", "C", 0), "B": fake("B", "A", 1), "C": fake("C", "B", 2)})
    except graph.CycleError as error:
        return f"{type(error).__name__}: {error}"
    raise AssertionError("사이클을 찾지 못했습니다")


def kahn_steps(commits) -> list[dict]:
    """엔진이 정한 순서대로 하나씩 꺼내면서 남은 부모 수를 센다. picked는 이번에 꺼내는 커밋이다."""
    order, left, steps = graph.topological_order(commits), {h: len(c.parents) for h, c in commits.items()}, []
    for i, picked in enumerate(order):
        if left[picked]:
            raise AssertionError("부모가 남은 커밋을 꺼냈습니다")
        steps.append({"picked": picked, "left": {h: n for h, n in left.items() if h not in order[:i]}})
        left = {h: n - (picked in commits[h].parents) for h, n in left.items()}
    return steps


def pair_data(session) -> list[dict]:
    """같은 두 커밋을 무방향과 부모 방향으로 찾은 결과. 순서: 조상, 형제, 자손."""
    commits = session.repo.commits
    h = list(commits)
    return [{"kind": kind, "ends": [h[a], h[b]], "both": graph.shortest_path(commits, h[a], h[b]),
             "parents": graph.directed_shortest_path(commits, h[a], h[b])}
            for kind, a, b in (("조상으로", 2, 0), ("형제 브랜치로", 1, 3), ("자손으로", 0, 2))]


def order_data() -> dict:
    session, _ = film.run_session(MIXED)
    commits = session.repo.commits
    return {"commits": film.commit_rows(session), "plain": [c.hash for c in session.repo.sorted_log("author")],
            "log": graph.topological_order(commits), "priority": graph.topological_order(commits, BY_AUTHOR)}


def growth(size) -> dict:
    """커밋 size개짜리 일직선 이력에서 처음과 끝 커밋의 PATH가 방문한 커밋 수, 정렬의 비교 횟수, 모든 커밋에 든 단어의 검색 결과 수."""
    authors, calls = ("Carol", "Alice", "Bob"), []
    session, _ = film.run_session(('init "Alice"',))
    for i in range(size):
        session.repo.set_user(authors[i * 7 % 3])
        session.repo.commit(f"Change {i}")
    commits = session.repo.commits
    visited = graph.bfs_distances([list(commits)[-1]], graph.undirected_neighbors(commits))
    merge_sort(list(commits.values()), lambda c: calls.append(1) or BY_AUTHOR(c))
    return {"path": len(visited), "sort": len(calls) // 2, "search": len(session.repo.search_keyword("change"))}


def scan_data() -> dict:
    """커밋 200개 가운데 세 개에만 login이 들어 있다."""
    places = (37, 98, 161)
    session, _ = film.run_session(('init "Alice"',))
    for i in range(SCANNED):
        session.repo.commit("Fix login" if i in places else f"Change {i}")
    found = [c.hash for c in session.repo.search_keyword("login")]
    return {"total": len(session.repo.commits), "places": [i for i, h in enumerate(session.repo.commits) if h in found], "found": found}


def build() -> dict:
    release, ran = film.run_session((*RELEASE, "log"))
    authors, _ = film.run_session(film.AUTHORS)
    commits = release.repo.commits
    goal = list(commits)[3]
    return {
        "scenes": answers.scenes(), "init": init_data(), "steps": branch_steps(), "commits": film.commit_rows(release),
        "order": graph.topological_order(commits), "paths": path_data(), "ancestors": ancestor_data(release),
        "people": film.commit_rows(authors), "queries": query_data(authors), "hash": hash_data(), "index": index_data(),
        "modules": quote("repository.py", "from mini_git import graph", "from mini_git.sorting"),
        "doc": quote("sorting.py", '"""안정', '"""', after="def merge_sort(")[:1] + quote("sorting.py", "시간복잡도", "안정성", after="def merge_sort("),
        "comment": quote("sorting.py", "# 스택은", "# 스택은"), "stable": quote("sorting.py", "if key_of(left", "if key_of(left"),
        "cycle": cycle_error(), "kahn": kahn_steps(commits),
        "dist": graph.bfs_distances([goal], graph.undirected_neighbors(commits)), "goal": goal,
        "bench": [list(row) for row in film.BENCH_ROWS if row[1] == film.BENCH_SIZE], "scan": scan_data(),
        "growth": [growth(SMALL), growth(LARGE)], "pairs": pair_data(release),
        "directed": quote("graph.py", "dist = bfs_distances([goal], lambda", "return _walk", after="def directed_shortest_path("),
        "mixed": order_data(),
    }


def read(folder, name) -> str:
    with open(os.path.join(folder, name), encoding="utf-8") as fh:
        return fh.read()


def pack(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def render_stage() -> str:
    scripts = "\n".join([*(read(VIDEO, name) for name in SHARED), *(read(HERE, name) for name in CODE)])
    return read(HERE, "stage_template.html").replace(film.SCRIPT_MARK, scripts).replace(film.DATA_MARK, pack(build()))


def render_player() -> str:
    keep = ("id", "name", "group", "question", "start", "dur", "lines", "basis")
    return read(HERE, "template.html").replace(film.DATA_MARK, pack([{key: scene[key] for key in keep} for scene in answers.scenes()]))


PAGES = {"stage.html": render_stage, "index.html": render_player}


def main() -> None:
    for name, render in PAGES.items():
        path = os.path.join(HERE, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render())
        print(f"{path} ({os.path.getsize(path):,} bytes)")


if __name__ == "__main__":
    main()
