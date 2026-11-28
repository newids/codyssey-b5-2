"""(보너스) LCS 기반 줄 단위 diff."""

from __future__ import annotations

COMMON, REMOVED, ADDED = "  ", "- ", "+ "


def lcs_table(old: list[str], new: list[str]) -> list[list[int]]:
    """dp[i][j] = old[i:]와 new[j:]의 최장 공통 부분수열 길이. 시간·공간 O(n·m)"""
    n, m = len(old), len(new)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if old[i] == new[j]:
                dp[i][j] = dp[i + 1][j + 1] + 1
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])
    return dp


def diff_lines(old: list[str], new: list[str]) -> list[str]:
    """공통 줄은 '  ', 삭제는 '- ', 추가는 '+ ' 접두사를 붙여 반환한다."""
    dp = lcs_table(old, new)
    result: list[str] = []
    i = j = 0
    while i < len(old) and j < len(new):
        if old[i] == new[j]:
            result.append(COMMON + old[i])
            i, j = i + 1, j + 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            result.append(REMOVED + old[i])
            i += 1
        else:
            result.append(ADDED + new[j])
            j += 1
    result.extend(REMOVED + line for line in old[i:])
    result.extend(ADDED + line for line in new[j:])
    return result


def diff_files(path_a: str, path_b: str) -> list[str]:
    """두 텍스트 파일을 읽어 diff. 파일이 없으면 FileNotFoundError를 그대로 올린다."""
    with open(path_a, encoding="utf-8") as fa, open(path_b, encoding="utf-8") as fb:
        return diff_lines(fa.read().splitlines(), fb.read().splitlines())
