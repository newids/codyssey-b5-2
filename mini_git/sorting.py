"""정렬 알고리즘 직접 구현 (sorted(), list.sort() 미사용).

모든 함수는 원본을 바꾸지 않고 새 리스트를 반환하며,
`key` 함수로 비교 기준을 바꿀 수 있다.
"""

from __future__ import annotations

from typing import Callable, TypeVar

T = TypeVar("T")
KeyFunc = Callable[[T], object]


def _identity(item: object) -> object:
    return item


def merge_sort(items: list[T], key: KeyFunc | None = None) -> list[T]:
    """안정(stable) 병합 정렬. LOG --sort-by 에서 사용한다.

    시간복잡도: 최선/평균/최악 O(n log n)
    공간복잡도: O(n)
    안정성: 안정 — 병합할 때 키가 같으면 왼쪽(먼저 있던) 원소를 먼저 가져간다.
    """
    key_of = key or _identity
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key_of)
    right = merge_sort(items[mid:], key_of)
    return _merge(left, right, key_of)


def _merge(left: list[T], right: list[T], key_of: KeyFunc) -> list[T]:
    """정렬된 두 리스트를 하나로 합친다. `<=` 비교가 안정성을 보장한다."""
    merged: list[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key_of(left[i]) <= key_of(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items: list[T], key: KeyFunc | None = None) -> list[T]:
    """퀵 정렬(첫 원소 피벗, 3-way 분할). 벤치마크 비교용.

    시간복잡도: 평균 O(n log n), 최악 O(n^2) (이미 정렬된 입력에서 피벗이 한쪽 끝)
    안정성: 이 구현은 분할을 새 리스트로 해서 안정적이지만,
            일반적인 제자리(in-place) 퀵 정렬은 불안정하다.
    재귀 대신 명시적 스택을 써서 최악 입력에서도 재귀 한도에 걸리지 않는다.
    """
    key_of = key or _identity
    result: list[T] = []
    stack: list[tuple[bool, list[T]]] = [(False, list(items))]
    while stack:
        is_done, part = stack.pop()
        if is_done or len(part) <= 1:
            result.extend(part)
            continue
        pivot = key_of(part[0])
        less = [x for x in part if key_of(x) < pivot]
        equal = [x for x in part if key_of(x) == pivot]
        greater = [x for x in part if key_of(x) > pivot]
        # 스택은 LIFO이므로 greater → equal → less 순으로 넣어야 less가 먼저 처리된다.
        stack.append((False, greater))
        stack.append((True, equal))
        stack.append((False, less))
    return result


def insertion_sort(items: list[T], key: KeyFunc | None = None) -> list[T]:
    """삽입 정렬. 벤치마크 비교용.

    시간복잡도: 최선 O(n) (이미 정렬됨), 평균/최악 O(n^2)
    안정성: 안정 — 키가 '더 클 때만' 뒤로 민다.
    """
    key_of = key or _identity
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        current_key = key_of(current)
        j = i - 1
        while j >= 0 and key_of(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


SORT_ALGORITHMS: dict[str, Callable[..., list]] = {
    "merge": merge_sort,
    "quick": quick_sort,
    "insertion": insertion_sort,
}
