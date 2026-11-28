"""커밋 그래프 알고리즘: 위상 정렬(LOG), 최단 경로(PATH), 조상 탐색(ANCESTORS).

모든 함수는 `commits: dict[hash, Commit]`만 받는 순수 함수다(입출력·상태 변경 없음).
공통 부품인 `build_children`(역방향 인접 리스트)과 `bfs_distances`(범용 BFS)를
재사용해 세 명령이 같은 탐색 로직을 공유한다.
"""

from __future__ import annotations

from collections import deque
from typing import Callable, Iterable

from mini_git.commit import Commit
from mini_git.min_heap import MinHeap

Commits = dict[str, Commit]
NeighborFunc = Callable[[str], Iterable[str]]


class CycleError(ValueError):
    """위상 정렬 중 사이클이 발견됨(DAG가 아님)."""


def build_children(commits: Commits) -> dict[str, list[str]]:
    """parent hash → child hash 목록. 커밋은 부모만 알기 때문에 자식 방향은 따로 만든다.

    시간복잡도: O(V + E)
    """
    children: dict[str, list[str]] = {h: [] for h in commits}
    for commit_hash, commit in commits.items():
        for parent in commit.parents:
            children[parent].append(commit_hash)
    return children


def parent_neighbors(commits: Commits) -> NeighborFunc:
    """부모 방향(방향 그래프) 이웃 함수."""
    return lambda h: commits[h].parents


def undirected_neighbors(commits: Commits) -> NeighborFunc:
    """부모 + 자식(무방향 그래프) 이웃 함수."""
    children = build_children(commits)
    return lambda h: list(commits[h].parents) + children[h]


def bfs_distances(sources: Iterable[str], neighbors: NeighborFunc) -> dict[str, int]:
    """sources에서 시작하는 BFS. 도달한 노드 → 간선 수 거리(방문 순서 유지).

    간선 가중치가 모두 1이므로 BFS가 처음 도달한 거리가 최단 거리다.
    시간복잡도: O(V + E)
    """
    dist: dict[str, int] = {}
    queue: deque[str] = deque()
    for source in sources:
        if source not in dist:
            dist[source] = 0
            queue.append(source)
    while queue:
        current = queue.popleft()
        for nxt in neighbors(current):
            if nxt not in dist:
                dist[nxt] = dist[current] + 1
                queue.append(nxt)
    return dist


def topological_order(
    commits: Commits, priority: Callable[[Commit], object] | None = None
) -> list[str]:
    """부모가 항상 자식보다 먼저 오는 순서(Kahn 알고리즘).

    - 진입 차수 = 부모 수. 0인 커밋(루트)부터 꺼낸다.
    - 준비된 커밋이 여럿이면 priority(기본: 생성 순번 seq)가 작은 것부터 꺼내 출력을 고정한다.
      준비 목록은 직접 구현한 최소 힙으로 관리한다.
    - priority를 (author, timestamp, seq)로 바꾸면 "부모-자식 선후를 지키면서
      가능한 한 작성자 순"인 로그가 된다(평가 항목 4 변형 질문).
    - 꺼낸 개수가 전체보다 적으면 사이클이 있다는 뜻이므로 CycleError.

    시간복잡도: O((V + E) log V)  (힙 연산 log V)
    """
    rank = priority or (lambda c: c.seq)
    children = build_children(commits)
    remaining = {h: len(set(c.parents)) for h, c in commits.items()}
    ready = MinHeap()
    for commit_hash, count in remaining.items():
        if count == 0:
            ready.push((rank(commits[commit_hash]), commits[commit_hash].seq), commit_hash)

    order: list[str] = []
    while ready:
        current = ready.pop()
        order.append(current)
        for child in set(children[current]):
            remaining[child] -= 1
            if remaining[child] == 0:
                ready.push((rank(commits[child]), commits[child].seq), child)

    if len(order) != len(commits):
        raise CycleError("cycle detected: commit graph is not a DAG")
    return order


def shortest_path(
    commits: Commits,
    start: str,
    goal: str,
    neighbors: NeighborFunc | None = None,
) -> list[str] | None:
    """간선 수가 최소인 경로 중 `h1->h2->...` 문자열이 사전순 최소인 경로. 없으면 None.

    1) goal에서 BFS로 모든 노드의 goal까지 거리를 구한다.
    2) start부터 "거리가 정확히 1 줄어드는 이웃 중 hash가 가장 작은 것"을 골라 전진한다.
       후보 경로는 시작점·길이가 같고 문자열은 앞에서부터 비교하므로,
       매 칸 가장 작은 hash를 고르는 탐욕 선택이 사전순 최소를 만든다.

    neighbors 기본값은 무방향(부모+자식)이다. 무방향 간선은 양쪽이 대칭이라
    goal에서 돌린 BFS 거리를 start 쪽에서 그대로 쓸 수 있다.
    방향 간선(부모 방향만)은 대칭이 아니므로 directed_shortest_path를 쓴다.

    시간복잡도: O(V + E)
    """
    step = neighbors or undirected_neighbors(commits)
    dist = bfs_distances([goal], step)
    return _walk_lexicographic(start, goal, dist, step)


def directed_shortest_path(commits: Commits, start: str, goal: str) -> list[str] | None:
    """'부모 방향만 허용'하는 최단 경로(평가 항목 4 변형 질문용).

    start에서 부모만 따라 goal에 가야 하므로 goal이 start의 조상일 때만 경로가 있다.
    goal까지의 거리는 goal에서 '자식 방향'으로 BFS해야 구할 수 있다.
    """
    children = build_children(commits)
    dist = bfs_distances([goal], lambda h: children[h])
    return _walk_lexicographic(start, goal, dist, parent_neighbors(commits))


def _walk_lexicographic(
    start: str, goal: str, dist: dict[str, int], forward: NeighborFunc
) -> list[str] | None:
    """거리표를 따라 start → goal로 걸으며 매 칸 가장 작은 hash를 고른다."""
    if start not in dist:
        return None
    path = [start]
    current = start
    while current != goal:
        best: str | None = None
        for nxt in forward(current):
            if dist.get(nxt) == dist[current] - 1 and (best is None or nxt < best):
                best = nxt
        if best is None:  # 거리표가 올바르면 도달하지 않는다
            return None
        current = best
        path.append(current)
    return path


def ancestors(commits: Commits, start: str) -> list[str]:
    """start에서 parents를 따라 도달 가능한 모든 커밋(자기 자신 제외), 가까운 순.

    merge 커밋이 있으면 같은 조상에 여러 길로 닿으므로 visited(dist의 키)로 중복을 막는다.
    시간복잡도: O(V + E)
    """
    dist = bfs_distances([start], parent_neighbors(commits))
    return [h for h in dist if h != start]


def is_ancestor(commits: Commits, maybe_ancestor: str, descendant: str) -> bool:
    """maybe_ancestor가 descendant 자신이거나 조상인지. MERGE의 'up to date' 판단에 사용."""
    return maybe_ancestor in bfs_distances([descendant], parent_neighbors(commits))
