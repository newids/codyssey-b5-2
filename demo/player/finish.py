"""명령이 끝난 뒤 출력을 보여 주는 마지막 단계. 에러 메시지의 원인도 여기서 설명한다."""

from __future__ import annotations

from mini_git.commands import INVALID_ARGS, NOT_INITIALIZED, SORT_KEYS

import panes

OUTPUT = ("cmd", "출력")


def error_reason(name, args, out) -> tuple[str, str, str] | None:
    """에러 출력이면 (한 일, 쉬운 설명, 관련 코드), 아니면 None."""
    if out == NOT_INITIALIZED:
        return ("저장소가 없어 먼저 INIT을 실행하라고 알립니다.",
                "INIT 전에는 커밋과 브랜치를 담을 저장소가 없습니다. help와 diff처럼 저장소가 필요 없는 명령만 쓸 수 있습니다.", "commands.execute")
    if out.startswith("Unknown command"):
        return ("{} 명령이 없어 에러를 출력합니다.".format(name),
                "명령 이름으로 처리 함수를 찾는 표에 없는 이름입니다.", "commands.execute")
    if out.startswith("Unknown branch"):
        return ("{} 브랜치가 없어 옮기지 않습니다.".format(args[0]),
                "브랜치 목록에서 이름을 먼저 확인합니다. HEAD는 원래 브랜치를 계속 가리킵니다.", "Repository.switch")
    if out.startswith("Unknown commit"):
        extra = " 두 hash 모두 없지만 첫 번째에서 바로 멈춥니다." if len(args) > 1 else ""
        return ("{} 커밋이 없어 탐색을 시작하지 않습니다.".format(args[0]),
                "커밋 저장소에서 hash를 먼저 조회합니다." + extra, "Repository.get_commit")
    if out.startswith("Branch already exists"):
        return ("{} 브랜치가 이미 있어 만들지 않습니다.".format(args[0]),
                "같은 이름을 다시 만들면 기존 브랜치가 가리키던 커밋을 잃을 수 있으므로 거부합니다.", "Repository.create_branch")
    if out == INVALID_ARGS:
        return invalid_args(name, args)
    return None


def invalid_args(name, args) -> tuple[str, str, str]:
    if name is None:
        return ("큰따옴표가 닫히지 않아 에러를 출력합니다.",
                "어디까지가 메시지인지 알 수 없어 명령을 나누는 단계에서 멈춥니다.", "parser.parse")
    if name == "init":
        return "사용자 이름이 없어 에러를 출력합니다.", "INIT에는 커밋 작성자로 쓸 이름이 하나 필요합니다.", "commands._init"
    if name == "commit":
        return ("메시지가 인자 {}개로 나뉘어 에러를 출력합니다.".format(len(args)),
                "공백이 있는 메시지는 따옴표로 감싸야 하나로 읽습니다. commit \"{}\"처럼 써야 합니다.".format(" ".join(args)), "commands._commit")
    if name == "log":
        return ("{} 기준은 지원하지 않아 에러를 출력합니다.".format(args[0].split("=")[-1]),
                "--sort-by에는 {}만 쓸 수 있습니다.".format("와 ".join(SORT_KEYS)), "commands._log")
    return "작성자 이름이 비어 있어 에러를 출력합니다.", "--author= 뒤에 찾을 이름이 있어야 합니다.", "commands._search"


def finish(t, name, args, out) -> None:
    """마지막 단계를 남긴다. 커밋처럼 앞 단계가 이미 결과를 보여 준 명령은 그대로 둔다."""
    reason = error_reason(name, args, out)
    if reason is not None:
        cap, why, src = reason
        shown = [panes.refs()] if t.repo else []
        t.step("error", cap, why + (" 저장소는 바뀌지 않습니다." if t.repo else ""), src, [("cmd", "에러 메시지")], shown=shown, show=True)
        return
    handler = HANDLERS.get(name)
    if handler is not None:
        handler(t, args, out)


def _init(t, args, out) -> None:
    again = " 전에 있던 커밋과 브랜치는 모두 사라집니다." if t.repo_count > 1 else ""
    t.step("ref", "main 브랜치를 만들고 HEAD와 사용자를 정합니다.",
           "아직 커밋이 없어 main은 아무것도 가리키지 않습니다. HEAD는 커밋이 아니라 브랜치 이름을 가리킵니다." + again,
           "Repository.__init__", [("refs", "초기 상태"), OUTPUT], shown=[panes.refs()], show=True)


def _status(t, args, out) -> None:
    tip = t.repo.head_commit
    t.step("out", "현재 브랜치, HEAD 커밋, 사용자를 출력합니다.",
           "HEAD에서 {} 브랜치로, 브랜치에서 {} 커밋으로 두 번 따라가면 현재 커밋을 알 수 있습니다.".format(t.repo.head, tip)
           if tip else "HEAD는 main을 가리키지만 main이 가리키는 커밋이 없어 (no commits)로 나옵니다.",
           "commands._status", [("refs", "현재 상태"), OUTPUT], shown=[panes.refs()], hot={tip: "on"} if tip else {}, show=True)


def _branch(t, args, out) -> None:
    tip = t.repo.head_commit
    t.step("ref", "{} 브랜치가 현재 커밋을 가리키게 합니다.".format(args[0]),
           "브랜치는 커밋을 가리키는 이름표입니다. 커밋을 복사하지 않으므로 바로 만들어집니다. HEAD는 아직 {}에 있습니다.".format(t.repo.head)
           if tip else "현재 커밋이 없어 새 브랜치도 아무 커밋을 가리키지 않습니다. 이 상태에서 각자 커밋하면 시작점이 2개가 됩니다.",
           "Repository.create_branch", [("graph", "이름표 추가"), ("refs", "브랜치 추가")] if tip else [("refs", "브랜치 추가")],
           shown=[panes.refs()], hot={tip: "on"} if tip else {}, show=True)


def _switch(t, args, out) -> None:
    tip = t.repo.head_commit
    t.step("ref", "HEAD가 {} 브랜치를 가리킵니다.".format(args[0]),
           "커밋과 브랜치는 그대로이고 HEAD만 바뀝니다. 다음 커밋은 {} 브랜치에 쌓입니다.".format(args[0]),
           "Repository.switch", [("graph", "HEAD 이동"), ("refs", "HEAD 변경")] if tip else [("refs", "HEAD 변경")],
           shown=[panes.refs()], hot={tip: "on"} if tip else {}, show=True)


def _user(t, args, out) -> None:
    t.step("ref", "현재 사용자를 {}{} 바꿉니다.".format(args[0], {"Bob": "으로"}.get(args[0], "로")),
           "다음 커밋부터 이 이름이 작성자로 기록됩니다. 이미 만든 커밋의 작성자는 바뀌지 않습니다.",
           "Repository.set_user", [("refs", "사용자 변경"), OUTPUT], ms=2400,
           shown=[panes.refs(), panes.index("au", t.repo)], show=True)


def _merge(t, args, out) -> None:
    if out.startswith("Already"):
        t.step("out", "합칠 것이 없어 커밋을 만들지 않습니다.",
               "{} 브랜치의 커밋이 이미 현재 커밋의 조상이기 때문입니다. 브랜치도 움직이지 않습니다.".format(args[0]),
               "Repository.merge", [OUTPUT, ("refs", "변화 없음")], shown=[panes.refs()], show=True)


def _log(t, args, out) -> None:
    if not t.repo.commits:
        t.step("out", "커밋이 없다고 알립니다.", "저장소는 있지만 출력할 커밋이 없습니다. 에러가 아니라 안내 메시지입니다.",
               "commands._log", [OUTPUT, ("graph", "비어 있음")], shown=[panes.refs()], show=True)
        return
    order = [line.split()[1] for line in out.splitlines() if line.startswith("commit ")]
    sort_by = args[0].split("=")[1] if args else None
    commits = t.repo.commits
    if sort_by is None:
        cap, src = "모든 부모가 자식보다 먼저 출력됩니다.", "commands._log"
        why = "각 줄의 <- 뒤가 부모 hash입니다. 그 hash가 항상 윗줄에 먼저 나온 것을 확인할 수 있습니다."
    elif sort_by == "date":
        cap, src = "오래된 커밋부터 시각 순서로 출력합니다.", "Repository.sorted_log"
        why = "커밋을 만든 순서와 시각 순서가 같아 결과도 정렬 전과 같습니다. 시각이 같으면 순번이 작은 커밋이 먼저입니다."
    else:
        cap, src = "작성자 이름 순서로 출력합니다.", "Repository.sorted_log"
        why = "작성자가 같으면 먼저 만든 커밋이 앞에 옵니다. 작성자순에서는 부모가 자식보다 뒤에 나올 수도 있습니다."
    sub = {"date": lambda h: commits[h].short_time()[11:16], "author": lambda h: commits[h].author}.get(sort_by, lambda h: "")
    t.step("out", cap, why, src, [OUTPUT, ("order", "출력 순서")], show=True,
           shown=[panes.chips("order", "출력 순서", [(h, sub(h)) for h in order], hot=order, group="m" if args else "z")],
           hot={h: "seen" for h in order})


def _path(t, args, out) -> None:
    start, goal = (a.lower() for a in args)
    if out == "No path":
        t.step("out", "두 커밋을 잇는 길이 없어 No path를 출력합니다.",
               "목표에서 BFS를 끝냈지만 출발점 {}에는 거리가 적히지 않았습니다. 시작점이 서로 달라 이어진 간선이 없습니다.".format(start),
               "graph.shortest_path", [OUTPUT, ("graph", "이어지지 않음")], show=True,
               shown=[panes.refs()], hot={start: "on", goal: "on"}, badge={"name": "숫자: 목표 {}까지 거리".format(goal), "v": t.dist})
        return
    route = out.replace("Path: ", "").split(" -> ")
    size = len(route) - 1
    why = "출발과 목표가 같으면 움직일 필요가 없습니다. 경로에는 자기 자신만 나옵니다." if not size else \
        "간선 {}개를 지나는 최단 경로입니다. 부모 방향만 허용했다면 목표가 출발점의 조상일 때만 경로가 나옵니다.".format(size)
    t.step("out", "길이 {}인 경로를 출력합니다.".format(size), why, "commands._path", [OUTPUT, ("graph", "최단 경로")], show=True,
           shown=[panes.chips("route", "최단 경로", [(h, "") for h in route], hot=route)],
           hot={h: "on" for h in route}, edges=list(zip(route, route[1:])))


def _ancestors(t, args, out) -> None:
    start = args[0].lower()
    found = [line.split()[1].rstrip(":") for line in out.splitlines() if line.startswith("- ")]
    cap = "조상 {}개를 가까운 순서로 출력합니다.".format(len(found)) if found else "조상이 없다고 알립니다."
    why = "발견한 커밋에서 자기 자신만 뺀 목록입니다. 갈라진 길이 다시 만나도 한 번씩만 나옵니다." if found else \
        "부모가 없는 루트 커밋이라 따라갈 곳이 없습니다."
    t.step("out", cap, why, "graph.ancestors", [OUTPUT, ("graph", "조상 {}개".format(len(found)))], show=True,
           shown=[panes.chips("found", "조상", [(h, "") for h in found], hot=found, group="f", empty="없음")],
           hot={**{h: "seen" for h in found}, start: "on"})


def _search(t, args, out) -> None:
    found = [line.split()[1].rstrip(":") for line in out.splitlines() if line.startswith("- ")]
    if found:
        cap, why = "커밋 {}개를 출력합니다.".format(len(found)), "색인에 만든 순서대로 적혀 있어 따로 정렬하지 않아도 오래된 커밋부터 나옵니다."
    else:
        cap, why = "찾은 커밋이 0개라고 출력합니다.", "색인에 없는 단어입니다. 커밋을 하나도 훑지 않고 바로 알 수 있습니다."
    t.step("out", cap, why, "commands.found", [OUTPUT, ("graph", "찾은 커밋" if found else "해당 없음")], show=True,
           shown=[panes.chips("found", "검색 결과", [(h, t.repo.commits[h].message) for h in found], hot=found, empty="없음")],
           hot={h: "on" for h in found})


def _help(t, args, out) -> None:
    t.step("out", "쓸 수 있는 명령을 모두 출력합니다.", "저장소가 필요 없는 명령이라 INIT 전에도 쓸 수 있습니다. 명령 이름은 대소문자를 구분하지 않습니다.",
           "commands.execute", [OUTPUT], shown=[panes.refs()] if t.repo else [], show=True)


HANDLERS = {
    "init": _init, "status": _status, "branch": _branch, "switch": _switch, "user": _user, "merge": _merge,
    "log": _log, "path": _path, "ancestors": _ancestors, "search": _search, "help": _help,
}
