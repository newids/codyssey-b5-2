"""직접 구현한 이진 최소 힙(heapq 미사용).

위상 정렬에서 '준비된 커밋 중 생성 순번이 가장 작은 것'을 O(log n)에 꺼내는 데 쓴다.
선형 탐색으로 최솟값을 찾으면 최악 O(V^2)이 되므로 힙으로 개선했다.
"""

from __future__ import annotations


class MinHeap:
    """(priority, value) 쌍을 priority 오름차순으로 꺼내는 이진 힙.

    priority는 비교 가능한 값이면 된다(int, tuple 등).

    - push: O(log n)
    - pop: O(log n)
    """

    def __init__(self) -> None:
        self._items: list[tuple[object, str]] = []

    def __len__(self) -> int:
        return len(self._items)

    def push(self, priority: object, value: str) -> None:
        """원소를 끝에 넣고 부모보다 작으면 위로 올린다(sift-up)."""
        self._items.append((priority, value))
        index = len(self._items) - 1
        while index > 0:
            parent = (index - 1) // 2
            if self._items[parent] <= self._items[index]:
                break
            self._swap(parent, index)
            index = parent

    def pop(self) -> str:
        """최솟값을 꺼낸다. 마지막 원소를 루트로 옮긴 뒤 아래로 내린다(sift-down)."""
        if not self._items:
            raise IndexError("pop from empty heap")
        self._swap(0, len(self._items) - 1)
        _, value = self._items.pop()
        self._sift_down(0)
        return value

    def _sift_down(self, index: int) -> None:
        size = len(self._items)
        while True:
            smallest = index
            for child in (2 * index + 1, 2 * index + 2):
                if child < size and self._items[child] < self._items[smallest]:
                    smallest = child
            if smallest == index:
                return
            self._swap(index, smallest)
            index = smallest

    def _swap(self, i: int, j: int) -> None:
        self._items[i], self._items[j] = self._items[j], self._items[i]
