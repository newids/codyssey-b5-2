"""(보너스) 정렬 알고리즘 성능 비교.

실행: `python -m mini_git.benchmark` 또는 REPL에서 `bench`
"""

from __future__ import annotations

import random
import time
from typing import Callable

from mini_git.sorting import SORT_ALGORITHMS

DEFAULT_SIZES = (100, 1000, 3000)
SEED = 42  # 재현 가능한 입력


def _time_once(sort_fn: Callable[[list[int]], list[int]], data: list[int]) -> float:
    start = time.perf_counter()
    sort_fn(data)
    return (time.perf_counter() - start) * 1000


def run_benchmark(sizes: tuple[int, ...] = DEFAULT_SIZES) -> list[tuple[str, int, str, float]]:
    """(입력 종류, 크기, 알고리즘, ms) 목록. random/sorted 두 종류 입력을 측정한다."""
    rng = random.Random(SEED)
    rows: list[tuple[str, int, str, float]] = []
    for size in sizes:
        random_data = [rng.randint(0, size) for _ in range(size)]
        inputs = {"random": random_data, "sorted": list(range(size))}
        for kind, data in inputs.items():
            for name, sort_fn in SORT_ALGORITHMS.items():
                rows.append((kind, size, name, _time_once(sort_fn, data)))
    return rows


def format_table(rows: list[tuple[str, int, str, float]]) -> str:
    """측정 결과를 마크다운 표로 만든다."""
    lines = ["| input | n | algorithm | ms |", "| --- | ---: | --- | ---: |"]
    lines += [f"| {kind} | {n} | {name} | {ms:.2f} |" for kind, n, name, ms in rows]
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_table(run_benchmark()))
