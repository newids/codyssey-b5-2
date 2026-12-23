"""시연 재생기 생성기.

    python3 demo/motion/build_motion.py      # demo/motion/index.html 을 다시 만든다

demo/0*.txt의 명령을 실제 Mini Git 엔진으로 실행하면서 상태를 기록하고(tracer.py),
그 기록을 template.html에 넣어 파일 하나짜리 HTML을 만든다. 화면의 상태와 출력은 모두 이 기록에서 나온다.

- 시계는 15분씩 가는 가짜 시계를 쓴다. 다시 만들어도 결과가 항상 같다.
- bench의 실행 시간만 예외로, scenario.BENCH_ROWS에 적어 둔 측정값을 쓴다.
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(HERE)
ROOT = os.path.dirname(DEMO)
for folder in (ROOT, HERE):
    if folder not in sys.path:
        sys.path.insert(0, folder)

import explain  # noqa: E402
import scenario  # noqa: E402
from finish import finish  # noqa: E402
from mini_git.commands import Session, execute  # noqa: E402
from mini_git.parser import ParseError, parse  # noqa: E402
from tracer import Tracer, patched_engine  # noqa: E402

EXIT_COMMANDS = ("exit", "quit")
START_TIME = datetime(2024, 1, 15, 9, 0, 0)
STEP_MINUTES = 15
DATA_MARK = "/*DATA*/[]"


@contextlib.contextmanager
def working_directory(path):
    """잠시 작업 폴더를 옮긴다. contextlib.chdir는 Python 3.11부터라 직접 만든다."""
    previous = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def demo_clock():
    """부를 때마다 15분씩 가는 시계. README의 실행 예시와 같은 시각이 나온다."""
    ticks = iter(range(10**6))
    return lambda: START_TIME + timedelta(minutes=STEP_MINUTES * next(ticks))


def read_commands(name) -> list[str]:
    """시나리오 파일에서 주석, 빈 줄, 종료 명령을 뺀 명령 목록."""
    with open(os.path.join(DEMO, name + ".txt"), encoding="utf-8") as fh:
        lines = [line.strip() for line in fh]
    return [line for line in lines if line and not line.startswith("#") and line.lower() not in EXIT_COMMANDS]


def split_command(line) -> tuple[str | None, tuple[str, ...]]:
    """(명령 이름, 인자). 따옴표가 닫히지 않아 나눌 수 없으면 이름이 None이다."""
    try:
        command = parse(line)
    except ParseError:
        return None, ()
    return command.name, command.args


def read_lines(path) -> list[str]:
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


def trace_command(tracer, session, line, chapter) -> dict:
    tracer.begin(line, brief=line.startswith(chapter["brief"]), index=chapter["index"])
    name, args = split_command(line)
    out = execute(session, line)
    if name == "diff":
        explain.diff_steps(tracer, read_lines(args[0]), read_lines(args[1]), out.splitlines())
    elif name == "bench":
        explain.bench_steps(tracer, scenario.BENCH_ROWS)
    finish(tracer, name, args, out)
    return {"line": line, "tokens": None if name is None else [name, *args], "out": out, "steps": tracer.steps}


def trace_file(source) -> list[dict]:
    """시나리오 파일 하나를 새 세션에서 실행해 장 목록으로 나눈다."""
    lines = read_commands(source["name"])
    planned = sum(chapter["size"] for chapter in source["chapters"])
    if planned != len(lines):
        raise ValueError("demo/{}.txt의 명령은 {}개인데 scenario.py의 장 구성은 {}개입니다.".format(
            source["name"], len(lines), planned))
    tracer, session = Tracer(), Session(clock=demo_clock())
    chapters, start = [], 0
    with patched_engine(tracer, scenario.BENCH_ROWS):
        for chapter in source["chapters"]:
            end = start + chapter["size"]
            commands = [trace_command(tracer, session, line, chapter) for line in lines[start:end]]
            shown = {key: chapter[key] for key in ("id", "label", "title", "desc")}
            chapters.append({**shown, "first": start == 0, "file": source["name"], "cmds": commands})
            start = end
    return with_fixed_layout(chapters)


def with_fixed_layout(chapters) -> list[dict]:
    """커밋이 늘어도 기존 노드가 움직이지 않도록, 저장소마다 최종 칸 수와 줄 순서를 미리 정한다."""
    states = [step["s"] for chapter in chapters for command in chapter["cmds"] for step in command["steps"]]
    layout: dict[int, tuple[int, list[str]]] = {}
    for state in states:
        used = {commit["b"] for commit in state["commits"]}
        layout[state["repo"]] = (len(state["commits"]), [name for name, _ in state["br"] if name in used])

    def placed(step):
        cols, lanes = layout[step["s"]["repo"]]
        return {**step, "s": {**step["s"], "cols": cols, "lanes": lanes}}

    return [{**chapter, "cmds": [{**command, "steps": [placed(step) for step in command["steps"]]}
                                 for command in chapter["cmds"]]} for chapter in chapters]


def trace_program(program) -> list[dict]:
    """프로그램에 속한 시나리오 파일을 차례로 실행한다. diff의 상대 경로 때문에 저장소 루트에서 돈다."""
    with working_directory(ROOT):
        return [chapter for source in program["files"] for chapter in trace_file(source)]


def build() -> list[dict]:
    """재생기에 넣을 전체 기록."""
    return [{"id": program["id"], "name": program["name"], "chapters": trace_program(program)}
            for program in scenario.PROGRAMS]


def render() -> str:
    with open(os.path.join(HERE, "template.html"), encoding="utf-8") as fh:
        template = fh.read()
    if DATA_MARK not in template:
        raise ValueError("template.html에 {} 자리가 없습니다.".format(DATA_MARK))
    data = json.dumps(build(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace(DATA_MARK, data)


def main() -> None:
    path = os.path.join(HERE, "index.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render())
    print("{} ({:,} bytes)".format(path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
