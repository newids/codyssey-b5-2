"""명령 처리: 파싱 → 인자 검증 → Repository 호출 → 출력 문자열 생성.

모든 핸들러는 출력할 문자열을 '반환'만 하고, print는 REPL(main.py)에서만 한다.
그래서 테스트는 반환값 비교만으로 CLI 전체를 검증할 수 있다.
"""

from __future__ import annotations

from datetime import datetime
from typing import Callable

from mini_git.benchmark import format_table, run_benchmark
from mini_git.commit import Commit
from mini_git.diff import diff_files
from mini_git.parser import ParseError, option_value, parse
from mini_git.repository import SORT_KEYS, Repository, RepoError

INVALID_ARGS = "Invalid args"
NOT_INITIALIZED = "Not initialized. Run: init <user_name>"

HELP_TEXT = """Commands (case-insensitive, quote arguments with spaces):
  init <user_name>              initialize repository (main branch, HEAD, user)
  branch <name>                 create branch at current HEAD
  switch <name>                 move HEAD to branch
  commit <message>              create commit on current branch
  log                           parents before children (topological order)
  log --sort-by=date|author     sorted log (merge sort, stable)
  path <hash1> <hash2>          shortest undirected path, else 'No path'
  ancestors <hash>              all reachable ancestors
  search <keyword>              keyword search (inverted index)
  search --author=<name>        author search (inverted index)
  status                        current branch / HEAD / user
  user <name>                   (extension) change current author
  merge <branch>                (bonus) create merge commit with 2 parents
  diff <file1> <file2>          (bonus) line diff using LCS
  bench                         (bonus) compare sorting algorithms
  help | exit | quit"""


class Session:
    """REPL 한 세션의 상태. INIT 전에는 repo가 None."""

    def __init__(self, clock: Callable[[], datetime] = datetime.now) -> None:
        self.repo: Repository | None = None
        self.clock = clock


Handler = Callable[[Repository, tuple[str, ...]], str]


# ---------- 출력 포맷 ----------
def format_commit(commit: Commit, *, show_branch: bool = True) -> str:
    """LOG 한 항목: 헤더 줄(hash, author, timestamp, 브랜치, 부모) + 메시지 줄."""
    header = f"commit {commit.hash} ({commit.author}, {commit.short_time()})"
    if show_branch:
        header += f" [{commit.branch}]"
        if commit.parents:
            header += " <- " + ", ".join(commit.parents)
    return f"{header}\n{commit.message}"


def format_list(title: str, commits: list[Commit]) -> str:
    """`- hash: message` 목록."""
    lines = [title] + [f"- {c.hash}: {c.message} ({c.author})" for c in commits]
    return "\n".join(lines)


def found(commits: list[Commit]) -> str:
    noun = "commit" if len(commits) == 1 else "commits"
    return format_list(f"Found {len(commits)} {noun}:" if commits else "Found 0 commits", commits)


# ---------- 핸들러 ----------
def is_valid_branch_name(name: str) -> bool:
    """공백·'='를 포함하거나 '-'로 시작하는(옵션과 헷갈리는) 이름은 거부한다."""
    return bool(name) and not name.startswith("-") and "=" not in name and not any(
        ch.isspace() for ch in name
    )


def _branch(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1 or not is_valid_branch_name(args[0]):
        return INVALID_ARGS
    repo.create_branch(args[0])
    return f"Created branch: {args[0]}"


def _switch(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1:
        return INVALID_ARGS
    repo.switch(args[0])
    return f"Switched to branch: {args[0]}"


def _commit(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1 or not args[0].strip():
        return INVALID_ARGS
    c = repo.commit(args[0])
    return f"[{c.branch} {c.hash}] {c.message}"


def _log(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) > 1:
        return INVALID_ARGS
    sort_by = option_value(args[0], "sort-by") if args else None
    if args and (sort_by is None or sort_by.lower() not in SORT_KEYS):
        return INVALID_ARGS
    if not repo.commits:
        return "No commits yet"
    if sort_by is None:
        return "\n".join(format_commit(c) for c in repo.log())
    commits = repo.sorted_log(sort_by.lower())
    return "\n".join(format_commit(c, show_branch=False) for c in commits)


def _path(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 2:
        return INVALID_ARGS
    route = repo.path(args[0], args[1])
    return "No path" if route is None else "Path: " + " -> ".join(route)


def _ancestors(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1:
        return INVALID_ARGS
    result = repo.ancestors(args[0])
    if not result:
        return f"No ancestors of {args[0]}"
    return format_list(f"Ancestors of {args[0]} ({len(result)}):", result)


def _search(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1:
        return INVALID_ARGS
    author = option_value(args[0], "author")
    if author is not None:
        return found(repo.search_author(author)) if author.strip() else INVALID_ARGS
    if args[0].startswith("--") or not args[0].strip():
        return INVALID_ARGS
    return found(repo.search_keyword(args[0]))


def _status(repo: Repository, args: tuple[str, ...]) -> str:
    if args:
        return INVALID_ARGS
    head = repo.head_commit or "(no commits)"
    branches = ", ".join(
        f"*{name}" if name == repo.head else name for name in repo.branches
    )
    return (
        f"Current branch: {repo.head}\nHEAD: {head}\n"
        f"Current user: {repo.user}\nBranches: {branches}"
    )


def _user(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1 or not args[0].strip():
        return INVALID_ARGS
    repo.set_user(args[0])
    return f"Current user: {args[0]}"


def _merge(repo: Repository, args: tuple[str, ...]) -> str:
    if len(args) != 1:
        return INVALID_ARGS
    c = repo.merge(args[0])
    if c is None:
        return "Already up to date."
    return f"[{c.branch} {c.hash}] {c.message}\nMerge: {' '.join(c.parents)}"


HANDLERS: dict[str, Handler] = {
    "branch": _branch,
    "switch": _switch,
    "commit": _commit,
    "log": _log,
    "path": _path,
    "ancestors": _ancestors,
    "search": _search,
    "status": _status,
    "user": _user,
    "merge": _merge,
}


# ---------- 저장소가 필요 없는 명령 ----------
def _init(session: Session, args: tuple[str, ...]) -> str:
    if len(args) != 1 or not args[0].strip():
        return INVALID_ARGS
    session.repo = Repository(args[0], clock=session.clock)
    return f"Initialized repository.\nCurrent branch: main\nCurrent user: {args[0]}"


def _diff(args: tuple[str, ...]) -> str:
    if len(args) != 2:
        return INVALID_ARGS
    try:
        lines = diff_files(args[0], args[1])
    except FileNotFoundError as exc:
        return f"File not found: {exc.filename}"
    except (OSError, UnicodeDecodeError) as exc:
        return f"Cannot read file: {exc}"
    return "\n".join(lines) if lines else "(both files are empty)"


def execute(session: Session, line: str) -> str:
    """한 줄을 실행하고 출력할 문자열을 반환한다."""
    try:
        command = parse(line)
    except ParseError:
        return INVALID_ARGS
    name, args = command.name, command.args
    if name == "":
        return ""
    if name == "help":
        return HELP_TEXT
    if name == "init":
        return _init(session, args)
    if name == "diff":
        return _diff(args)
    if name == "bench":
        return format_table(run_benchmark()) if not args else INVALID_ARGS
    handler = HANDLERS.get(name)
    if handler is None:
        return f"Unknown command: {name}"
    if session.repo is None:
        return NOT_INITIALIZED
    try:
        return handler(session.repo, args)
    except RepoError as exc:
        return str(exc)
