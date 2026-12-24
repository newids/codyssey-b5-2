"""가이드 7장 최종 체크리스트를 실제로 검사한다. 영상에는 여기서 통과한 항목만 체크로 나온다."""

from __future__ import annotations

import ast
import glob
import os
import subprocess
import sys

from mini_git.commands import Session, execute
from mini_git.repository import Repository

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAIN = os.path.join(ROOT, "main.py")


def _run(*lines: str) -> list[str]:
    session = Session()
    return [execute(session, line) for line in lines]


def _diamond() -> tuple[Repository, list[str]]:
    """root에서 갈라졌다가 merge로 다시 만나는 저장소와 생성 순서대로의 hash."""
    repo = Repository("Alice")
    repo.commit("Initial commit")
    repo.create_branch("feature")
    repo.switch("feature")
    repo.commit("Add login feature")
    repo.switch("main")
    repo.commit("Add payment feature")
    repo.merge("feature")
    return repo, list(repo.commits)


def _trees() -> list[ast.Module]:
    paths = [MAIN, *glob.glob(os.path.join(ROOT, "mini_git", "*.py"))]
    trees = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            trees.append(ast.parse(fh.read()))
    return trees


def no_builtin_sort() -> bool:
    calls = [node.func for tree in _trees() for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return not any((isinstance(f, ast.Name) and f.id == "sorted") or (isinstance(f, ast.Attribute) and f.attr == "sort")
                   for f in calls)


def case_insensitive() -> bool:
    return len({_run(f'{name} "Alice"')[0] for name in ("INIT", "init", "Init")}) == 1


def quoted_argument() -> bool:
    return _run("init Alice", 'commit "Add login"')[1].endswith("] Add login")


def example_scenario() -> bool:
    out = _run('init "Alice"', 'commit "Initial commit"', "branch feature", "switch feature",
               'commit "Add login feature"', "switch main", 'commit "Add payment feature"', "log", 'search "login"')
    messages = out[7].splitlines()[1::2]
    return (out[0].splitlines() == ["Initialized repository.", "Current branch: main", "Current user: Alice"]
            and out[2] == "Created branch: feature" and out[3] == "Switched to branch: feature"
            and messages == ["Initial commit", "Add login feature", "Add payment feature"]
            and out[8].startswith("Found 1 commit:") and "Add login feature" in out[8])


def parents_first() -> bool:
    repo, _ = _diamond()
    order = [commit.hash for commit in repo.log()]
    return all(order.index(parent) < order.index(c.hash) for c in repo.commits.values() for parent in c.parents)


def path_rules() -> bool:
    repo, (root, login, payment, merge) = _diamond()
    split = Repository("Alice")
    split.create_branch("orphan")
    first = split.commit("A on main")
    split.switch("orphan")
    second = split.commit("B on orphan")
    return repo.path(root, merge) == [root, min(login, payment), merge] and split.path(first.hash, second.hash) is None


def ancestors_once() -> bool:
    repo, hashes = _diamond()
    found = [commit.hash for commit in repo.ancestors(hashes[-1])]
    return len(found) == len(set(found)) and set(found) == set(hashes[:-1])


class _NoScan(dict):
    """hash 조회만 되고 전체 순회는 막은 커밋 저장소."""

    def _blocked(self, *_):
        raise AssertionError("전체 커밋을 순회했습니다")

    __iter__ = keys = values = items = _blocked


def search_uses_index() -> bool:
    repo, hashes = _diamond()
    repo.commits = _NoScan(repo.commits)
    return hashes[1] in [commit.hash for commit in repo.search_keyword("LOGIN")]


def error_messages() -> bool:
    out = _run("init Alice", "commit Add login", "switch x", "ancestors x")
    return out[1:] == ["Invalid args", "Unknown branch: x", "Unknown commit: x"]


def clean_exit() -> bool:
    return all(subprocess.run([sys.executable, MAIN], input=text, capture_output=True, text=True, timeout=20).returncode == 0
               for text in ("exit\n", "quit\n", ""))


def has_docstrings() -> bool:
    kinds = (ast.FunctionDef, ast.ClassDef)
    nodes = [node for tree in _trees() for node in tree.body if isinstance(node, kinds) and not node.name.startswith("_")]
    return all(ast.get_docstring(node) for node in nodes if isinstance(node, ast.ClassDef)
               or node.name in ("main", "parse", "execute", "merge_sort", "topological_order", "shortest_path", "ancestors"))


def has_files() -> bool:
    return all(os.path.isfile(os.path.join(ROOT, name)) for name in ("main.py", "README.md"))


CHECKS = (
    ("sorted(), .sort() 호출 0개", no_builtin_sort),
    ("명령어 대소문자 구분 없음", case_insensitive),
    ("따옴표 인자는 하나로 처리", quoted_argument),
    ("결과 예시 시나리오 재현", example_scenario),
    ("log는 부모가 항상 먼저", parents_first),
    ("path 동률은 사전순, 끊기면 No path", path_rules),
    ("ancestors는 merge 뒤에도 중복 없음", ancestors_once),
    ("search는 역색인만 조회", search_uses_index),
    ("에러 메시지 3종 일치", error_messages),
    ("exit, quit, Ctrl+D 정상 종료", clean_exit),
    ("주요 함수와 클래스에 docstring", has_docstrings),
    ("main.py와 README.md", has_files),
)


def run_checks() -> list[dict]:
    return [{"label": label, "ok": bool(check())} for label, check in CHECKS]
