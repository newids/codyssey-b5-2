"""Mini Git 엔트리 포인트 (REPL).

실행: python main.py
시연: python main.py < demo/01_basic.txt   (파이프 입력 시 명령을 화면에 함께 표시)
"""

from __future__ import annotations

import sys

from mini_git.commands import Session, execute

PROMPT = "mini-git> "
EXIT_COMMANDS = ("exit", "quit")


def main() -> None:
    """`mini-git>` 프롬프트에서 명령을 반복 처리한다. exit/quit/Ctrl+D로 종료."""
    session = Session()
    is_interactive = sys.stdin.isatty()
    while True:
        try:
            line = input(PROMPT).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not is_interactive:
            print(line)  # 파일로 입력할 때도 실행 기록이 읽히도록 명령을 표시
        if not line or line.startswith("#"):
            continue
        if line.lower() in EXIT_COMMANDS:
            print("Bye.")
            break
        print(execute(session, line))
        print()


if __name__ == "__main__":
    main()
