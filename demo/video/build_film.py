"""수행 과정 영상 생성기.

    python3 demo/video/build_film.py      # demo/video/index.html 을 다시 만든다
    python3 demo/video/render_film.py     # index.html 을 mini-git-guide.mp4 로 녹화한다

docs/01_GUIDE.md의 Step 1~9와 실행 결과를 한 편의 모션 그래픽으로 만든다.
hash, 출력, 정렬 순서, 색인, 경로, 체크리스트는 모두 실제 엔진을 실행해 얻는다.
bench의 실행 시간만 시연 재생기와 같은 측정값(scenario.BENCH_ROWS)을 쓴다.
"""

from __future__ import annotations

import ast
import glob
import hashlib
import json
import os
import sys
import textwrap
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(HERE)
ROOT = os.path.dirname(DEMO)
for folder in (ROOT, HERE, os.path.join(DEMO, "player")):
    if folder not in sys.path:
        sys.path.insert(0, folder)

from checks import run_checks  # noqa: E402
from mini_git import graph  # noqa: E402
from mini_git.commands import Session, execute  # noqa: E402
from mini_git.commit import make_hash  # noqa: E402
from mini_git.diff import diff_files  # noqa: E402
from mini_git.inverted_index import tokenize  # noqa: E402
from mini_git.parser import parse  # noqa: E402
from mini_git.repository import SORT_KEYS  # noqa: E402
from mini_git.sorting import merge_sort  # noqa: E402
from scenario import BENCH_ROWS  # noqa: E402

START_TIME = datetime(2024, 1, 15, 9, 0, 0)
STEP_MINUTES = 15
BENCH_SIZE = 3000
SCRIPTS = ("kit.js", "motion.js", "build_scenes.js", "relay_scenes.js", "hub_scene.js", "result_scenes.js",
           "tour_scenes.js", "cues.js", "player.js")
SCRIPT_MARK, DATA_MARK = "/*SCRIPTS*/", "/*DATA*/null"

BASIC = ('init "Alice"', 'commit "Initial commit"', "branch feature", "switch feature",
         'commit "Add login feature"', "switch main", 'commit "Add payment feature"')
AUTHORS = ('init "Alice"', 'commit "Initial commit"', 'user "Bob"', 'commit "Fix login bug"', 'user "Alice"',
           'commit "Add login page"', 'user "Carol"', 'commit "Update README"', 'user "Bob"',
           'commit "Refactor payment module"')
# 필름스트립 카드에 코드를 인용할 정의: (파일, 함수나 클래스 이름, 줄 수)
EVIDENCE = (("sorting.py", "merge_sort", 7), ("graph.py", "bfs_distances", 6), ("commit.py", "Commit", 7),
            ("repository.py", "__init__", 6))
HUB_ROLES = {"benchmark": "정렬 성능 측정", "commit": "커밋 노드", "diff": "파일 비교", "parser": "명령 해석",
             "repository": "저장소와 HEAD"}
ERRORS = (((), "log"), (("init Alice",), "foo"), (("init Alice",), "switch nope"),
          (("init Alice",), "branch main"), (("init Alice",), "ancestors zzzz"))


def demo_clock():
    """부를 때마다 15분씩 가는 시계. 다시 만들어도 결과가 같다."""
    ticks = iter(range(10**6))
    return lambda: START_TIME + timedelta(minutes=STEP_MINUTES * next(ticks))


def run_session(lines) -> tuple[Session, list[dict]]:
    session = Session(clock=demo_clock())
    return session, [{"line": line, "out": execute(session, line)} for line in lines]


def commit_rows(session) -> list[dict]:
    return [{"hash": c.hash, "message": c.message, "author": c.author, "time": c.short_time(),
             "parents": list(c.parents), "branch": c.branch} for c in session.repo.commits.values()]


def hash_rows() -> list[dict]:
    """작성자와 메시지가 같고 순번만 다른 두 입력의 SHA-1."""
    rows = []
    for seq in (0, 1):
        source = f"{seq}|Alice|Initial commit"
        rows.append({"source": source, "digest": hashlib.sha1(source.encode()).hexdigest(),
                     "hash": make_hash(seq, "Alice", "Initial commit", {})})
    return rows


def sort_stages(commits) -> list[list[list[int]]]:
    """병합 정렬이 나누고 합치는 단계. 값은 처음 순서의 번호이고, 합치는 일은 실제 merge_sort가 한다."""
    levels = [[list(range(len(commits)))]]
    while any(len(group) > 1 for group in levels[-1]):
        levels.append([part for group in levels[-1]
                       for part in ((group[:len(group) // 2], group[len(group) // 2:]) if len(group) > 1 else (group,))])
    key = SORT_KEYS["author"]
    merged = [[merge_sort(group, lambda i: key(commits[i])) for group in level] for level in levels[-2::-1]]
    return levels + merged


def graph_data(session) -> dict:
    commits = session.repo.commits
    root, merge = next(iter(commits)), list(commits)[-1]
    return {"order": graph.topological_order(commits), "start": root, "goal": merge,
            "dist": graph.bfs_distances([merge], graph.undirected_neighbors(commits)),
            "path": execute(session, f"path {root} {merge}"),
            "ancestors": graph.ancestors(commits, merge)}


def index_data(session) -> dict:
    commits = list(session.repo.commits.values())
    terms = list(dict.fromkeys(token for c in commits for token in tokenize(c.message)))
    return {"commits": commit_rows(session),
            "postings": [[term, session.repo.keyword_index.lookup(term)] for term in terms],
            "found": [c.hash for c in session.repo.search_keyword("LOGIN")]}


def parse_data() -> list[dict]:
    rows = []
    for line in ('COMMIT "Add login"', "commit Add login"):
        command = parse(line)
        _, ran = run_session(("init Alice", line))
        rows.append({"line": line, "name": command.name, "args": list(command.args), "out": ran[-1]["out"]})
    return rows


def read_source(name) -> str:
    with open(os.path.join(ROOT, "mini_git", name), encoding="utf-8") as fh:
        return fh.read()


def quote_code(file, name, count) -> dict:
    """정의의 docstring 바로 다음 줄부터 소스를 그대로 인용한다."""
    source = read_source(file)
    target = next(node for node in ast.walk(ast.parse(source)) if getattr(node, "name", None) == name)
    first = target.body[1].lineno - 1
    lines = source.splitlines()[first:first + count]
    return {"file": file, "code": textwrap.dedent("\n".join(lines)).splitlines()}


def hub_modules() -> list[dict]:
    """commands.py가 불러오는 mini_git 모듈. 소스의 import 문에서 얻는다."""
    names = [node.module.split(".")[1] for node in ast.parse(read_source("commands.py")).body
             if isinstance(node, ast.ImportFrom) and node.module.startswith("mini_git.")]
    return [{"file": f"{name}.py", "role": HUB_ROLES[name]} for name in names]


def test_counts() -> list[dict]:
    rows = []
    for path in glob.glob(os.path.join(ROOT, "tests", "test_*.py")):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        count = sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test_") for n in ast.walk(tree))
        rows.append({"file": os.path.basename(path), "count": count})
    return merge_sort(rows, lambda row: row["file"])


def read_lines(name) -> list[str]:
    with open(os.path.join(DEMO, name), encoding="utf-8") as fh:
        return fh.read().splitlines()


def build() -> dict:
    """영상에 넣을 전체 데이터."""
    basic, basic_ran = run_session(BASIC)
    first, last = list(basic.repo.commits)[0], list(basic.repo.commits)[-1]
    finale = [{"line": line, "out": execute(basic, line)} for line in ("log", f"path {first} {last}", 'search "login"')]
    diamond, _ = run_session((*BASIC, "merge feature"))
    authors, _ = run_session(AUTHORS)
    return {
        "commits": commit_rows(diamond), "hashes": hash_rows(), "graph": graph_data(diamond),
        "sort": {"stages": sort_stages(list(authors.repo.commits.values()))}, "index": index_data(authors),
        "parse": parse_data(), "errors": [run_session((*setup, line))[1][-1] for setup, line in ERRORS],
        "terminal": basic_ran + finale,
        "diff": {"old": read_lines("a.txt"), "new": read_lines("b.txt"),
                 "out": diff_files(os.path.join(DEMO, "a.txt"), os.path.join(DEMO, "b.txt"))},
        "bench": [list(row) for row in BENCH_ROWS if row[1] == BENCH_SIZE],
        "evidence": [quote_code(*item) for item in EVIDENCE], "hub": hub_modules(),
        "tests": test_counts(), "checks": run_checks(),
    }


def render() -> str:
    def read(name):
        with open(os.path.join(HERE, name), encoding="utf-8") as fh:
            return fh.read()

    data = json.dumps(build(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    scripts = "\n".join(read(name) for name in SCRIPTS)
    return read("template.html").replace(SCRIPT_MARK, scripts).replace(DATA_MARK, data)


def main() -> None:
    path = os.path.join(HERE, "index.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render())
    print(f"{path} ({os.path.getsize(path):,} bytes)")


if __name__ == "__main__":
    main()
