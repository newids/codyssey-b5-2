"""명령줄 파서: 명령어 대소문자 무시, 따옴표 인자, `--key=value` 옵션."""

from __future__ import annotations

import shlex
from dataclasses import dataclass


class ParseError(ValueError):
    """따옴표 짝이 맞지 않는 등 해석할 수 없는 입력."""


@dataclass(frozen=True)
class ParsedCommand:
    """해석된 한 줄. name은 소문자, args는 따옴표가 벗겨진 인자들."""

    name: str
    args: tuple[str, ...]


def parse(line: str) -> ParsedCommand:
    """'COMMIT "Add login"' → ParsedCommand('commit', ('Add login',)).

    shlex가 큰/작은따옴표와 `--author="Bob Kim"` 형태를 모두 처리한다.
    """
    try:
        tokens = shlex.split(line)
    except ValueError as exc:  # No closing quotation
        raise ParseError(str(exc)) from exc
    if not tokens:
        return ParsedCommand("", ())
    return ParsedCommand(tokens[0].lower(), tuple(tokens[1:]))


def option_value(arg: str, option: str) -> str | None:
    """arg가 `--option=value` 형식이면 value, 아니면 None. (옵션 이름은 대소문자 무시)"""
    prefix = f"--{option}="
    if arg.lower().startswith(prefix):
        return arg[len(prefix):]
    return None
