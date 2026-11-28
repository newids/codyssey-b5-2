# Mini Git 미션 수행 가이드

미션: **파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램 만들기** (B5-2)

이 문서는 무엇을, 어떤 순서로, 어떻게 만들면 되는지 단계별로 정리한 안내서입니다. 개념 설명은 `02_LEARNING.md`, 평가 대비 답변은 `03_EVALUATION.md`에 있습니다.

---

## 0. 한눈에 보기

만들 것은 **터미널에서 동작하는 작은 Git** 하나입니다. 파일 내용은 다루지 않고 **커밋 메타데이터(누가, 언제, 무슨 메시지로, 어떤 부모 위에)** 만 관리합니다.

```text
mini-git> init "Alice"
mini-git> commit "Initial commit"
[main a1b2c3d] Initial commit
mini-git> log
```

필요한 부품과 권장 파일 구성은 다음과 같습니다. 아래 표의 순서대로 쌓아 올리면 됩니다.

| 순서 | 부품 | 역할 | 파일 |
| --- | --- | --- | --- |
| 1 | 커밋 노드 | `hash, message, author, timestamp, parents` 보관 | `commit.py` |
| 2 | 정렬 알고리즘 | 병합 정렬 직접 구현, 비교 기준(key) 교체 가능 | `sorting.py` |
| 3 | 역색인 | `keyword → [hash]`, `author → [hash]` | `inverted_index.py` |
| 4 | 그래프 알고리즘 | 위상 정렬(LOG), BFS 최단 경로(PATH), 조상 탐색(ANCESTORS) | `graph.py` |
| 5 | 저장소 | 커밋 해시맵, 브랜치, HEAD, 현재 사용자, 해시 생성 | `repository.py` |
| 6 | 파서 + 명령 처리 + REPL | 입력 해석, 에러 메시지, 출력 포맷 | `parser.py`, `commands.py`, `main.py` |
| 7 | 문서 / 테스트 | 실행법, 설계 설명 / 단위·통합 테스트 | `README.md`, `tests/` |

핵심 원칙은 두 가지입니다.

- 알고리즘(정렬·탐색·인덱싱)은 **입출력과 분리된 순수 함수/클래스**로 만든다. 그래야 테스트하기 쉽고, 제약 사항("독립된 함수 또는 클래스로 분리")도 자연스럽게 충족된다.
- 아래(자료구조)부터 위(CLI)로 쌓는다. 한 층을 만들면 테스트로 확인한 뒤 다음 층으로 넘어간다.

---

## 1. 시작 전 꼭 알아둘 제약

| 제약 | 의미 | 실수하기 쉬운 지점 |
| --- | --- | --- |
| `sorted()`, `list.sort()` 금지 | 정렬은 직접 구현 | 출력 직전에 무심코 `sorted(results)`를 쓰는 경우. `heapq.nsmallest`처럼 사실상 정렬인 API도 피한다 |
| 그래프 전용 라이브러리 금지 | `networkx` 등 사용 불가 | BFS/DFS는 `list`/`dict`/`set`/`collections.deque`로 직접 |
| `list`, `dict`, `set` 사용 가능 | 커밋 저장소는 `dict[hash, Commit]`로 충분 | B5-1과 달리 해시맵을 직접 만들 필요 없음 |
| 파일 내용 추적 X | 커밋 = 메타데이터 | `add`, staging area 같은 기능은 만들지 않는다 |
| 영속성 불필요 | 메모리에서만 동작 | 프로그램을 종료하면 사라져도 된다 |
| Python 3.10+ | `str \| None`, `match` 문 사용 가능 | |
| docstring 필수 | 주요 함수/클래스에 설명 | 알고리즘 함수에는 시간복잡도까지 적어 두면 평가 때 유리하다 |

> `min()`, `max()`는 정렬 API가 아니므로 써도 되지만, 걱정된다면 직접 반복문으로 최솟값을 찾는 편이 안전합니다.

---

## 2. 프로젝트 구조 만들기

```text
codyssey-b5-2/
├── main.py              # 엔트리 포인트 (REPL)
├── README.md            # 실행법, 명령어, 설계·복잡도 설명
├── mini_git/
│   ├── __init__.py
│   ├── commit.py
│   ├── sorting.py
│   ├── inverted_index.py
│   ├── graph.py
│   ├── repository.py
│   ├── parser.py
│   └── commands.py
└── tests/
    ├── test_sorting.py
    ├── test_index.py
    ├── test_graph.py
    └── test_cli.py
```

테스트는 표준 라이브러리 `unittest`로 작성하면 별도 설치 없이 `python -m unittest`로 바로 돌릴 수 있습니다. `pytest`가 있다면 그것도 괜찮습니다.

---

## 3. 단계별 구현

### Step 1. 커밋 노드 (`commit.py`)

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Commit:
    """커밋 하나. 한 번 만들어지면 바뀌지 않는다(불변)."""

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]   # 0개(루트), 1개(일반), 2개(merge)
    seq: int                   # 생성 순서. 같은 초에 만든 커밋의 동률 처리용
    branch: str                # 생성 당시 브랜치 (LOG 출력 표시용, 선택)
```

- `frozen=True`로 두면 커밋이 수정되지 않는다는 Git의 성질이 코드에 그대로 드러납니다.
- `parents`를 `tuple`로 두는 이유도 같습니다(불변).
- `seq`는 필수 필드는 아니지만, 같은 초에 커밋이 여러 개 생기면 timestamp만으로는 순서를 정할 수 없어서 넣어 두면 편합니다.

### Step 2. 커밋 해시 생성 (`repository.py` 내부)

요구사항은 **세션 내 유일**입니다. 다음 두 방법 중 하나를 고르세요.

| 방법 | 예 | 장점 | 주의 |
| --- | --- | --- | --- |
| 증가 카운터 | `f"{seq:07x}"` → `0000001` | 중복이 구조적으로 불가능 | Git다운 느낌은 덜함 |
| 내용 해시 + 충돌 검사 | `sha1(seq\|author\|message\|time)[:7]` | 실제 Git과 비슷함 | 충돌 시 길이를 늘리는 처리가 필요 |

```python
import hashlib

HASH_LENGTH = 7


def make_hash(seq: int, author: str, message: str, timestamp: str,
              existing: dict) -> str:
    """seq를 섞어 SHA-1을 만들고, 앞 7자리가 이미 있으면 길이를 늘린다."""
    digest = hashlib.sha1(f"{seq}|{author}|{message}|{timestamp}".encode()).hexdigest()
    length = HASH_LENGTH
    while digest[:length] in existing:
        length += 1
    return digest[:length]
```

`seq`가 매번 달라지므로 같은 메시지로 두 번 커밋해도 해시가 다르게 나옵니다.

### Step 3. 저장소 (`repository.py`)

```python
class Repository:
    """커밋 그래프 + 브랜치 + HEAD + 현재 사용자 + 역색인."""

    def __init__(self, user: str):
        self.user = user
        self.commits: dict[str, Commit] = {}          # hash → Commit, O(1) 조회
        self.branches: dict[str, str | None] = {"main": None}  # 브랜치 → 커밋 hash
        self.head: str = "main"                        # HEAD = 현재 브랜치 이름
        self.keyword_index = InvertedIndex()
        self.author_index = InvertedIndex()
        self._seq = 0
```

HEAD는 **브랜치 이름**을 가리키고, 브랜치가 **커밋 hash**를 가리킵니다. 실제 Git도 `HEAD → refs/heads/main → 커밋` 구조입니다.

| 명령 | 해야 할 일 |
| --- | --- |
| `INIT <user>` | 새 `Repository` 생성. `branches={"main": None}`, `head="main"`, `user` 설정 |
| `BRANCH <name>` | 이미 있으면 에러. `branches[name] = branches[head]` (현재 커밋을 가리킴) |
| `SWITCH <name>` | 없으면 `Unknown branch: <name>`. `head = name` |
| `COMMIT <msg>` | 부모 = `branches[head]`(None이면 부모 없음). 새 커밋을 저장하고 `branches[head] = new_hash`, 역색인 갱신 |

`COMMIT`의 흐름:

```python
def commit(self, message: str) -> Commit:
    parent = self.branches[self.head]
    parents = () if parent is None else (parent,)
    now = datetime.now()
    commit_hash = make_hash(self._seq, self.user, message, now.isoformat(), self.commits)
    new_commit = Commit(commit_hash, message, self.user, now, parents, self._seq, self.head)

    self.commits[commit_hash] = new_commit
    self.branches[self.head] = commit_hash
    self._seq += 1
    self._index_commit(new_commit)      # 역색인 갱신 (Step 5)
    return new_commit
```

**DAG가 깨지지 않는 이유**: 부모는 항상 *이미 존재하는* 커밋이고, 한 번 저장된 커밋은 바뀌지 않습니다. 그래서 나중에 만든 커밋을 예전 커밋의 부모로 끼워 넣을 방법이 없고, 사이클도 생길 수 없습니다.

> **작성자가 여러 명인 데모를 하려면?** 요구사항에는 사용자 변경 명령이 없습니다. `INIT`을 다시 실행하면 저장소가 새로 만들어지므로, `USER <name>`처럼 **현재 사용자만 바꾸는 확장 명령**을 하나 추가하고 README에 적어 두면 `SEARCH --author`와 `LOG --sort-by=author`를 시연하기 좋습니다.

### Step 4. 정렬 알고리즘 (`sorting.py`)

**병합 정렬**을 권장합니다. 최악의 경우에도 `O(n log n)`이고 **안정 정렬**이라 동률 처리가 쉽습니다.

```python
from typing import Callable, TypeVar

T = TypeVar("T")


def merge_sort(items: list[T], key: Callable[[T], object]) -> list[T]:
    """안정 병합 정렬. 원본을 바꾸지 않고 새 리스트를 반환한다.

    시간복잡도: 평균/최악 O(n log n), 공간복잡도: O(n)
    """
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    return _merge(merge_sort(items[:mid], key), merge_sort(items[mid:], key), key)


def _merge(left: list[T], right: list[T], key: Callable[[T], object]) -> list[T]:
    result: list[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # '<=' 덕분에 같은 값이면 왼쪽(먼저 온 것)이 먼저 → 안정성
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
```

비교 기준은 `key` 함수로 바꿉니다.

```python
SORT_KEYS = {
    "date":   lambda c: (c.timestamp, c.seq),
    "author": lambda c: (c.author.lower(), c.timestamp, c.seq),
}
ordered = merge_sort(list(repo.commits.values()), SORT_KEYS["author"])
```

튜플 키를 쓰면 1순위 기준이 같을 때 2순위로 넘어갑니다. 동률 처리 규칙은 자유이지만 **README에 명시**해 두세요.

### Step 5. 역색인 (`inverted_index.py`)

```python
class InvertedIndex:
    """term → commit hash 목록. 검색 시 전체 커밋을 순회하지 않는다."""

    def __init__(self) -> None:
        self._postings: dict[str, list[str]] = {}

    def add(self, term: str, commit_hash: str) -> None:
        bucket = self._postings.setdefault(term, [])
        if not bucket or bucket[-1] != commit_hash:   # "fix fix bug"처럼 같은 단어 반복 시 중복 방지
            bucket.append(commit_hash)

    def lookup(self, term: str) -> list[str]:
        return list(self._postings.get(term, []))      # 복사본 반환 (내부 상태 보호)
```

커밋을 만들 때 인덱스를 갱신합니다.

```python
def _index_commit(self, c: Commit) -> None:
    for token in c.message.split():                  # 요구사항: 공백 split
        self.keyword_index.add(token.lower(), c.hash) # 요구사항: lower 정규화
    self.author_index.add(c.author.lower(), c.hash)
```

- `SEARCH <keyword>`를 처리할 때도 검색어를 `lower()` 해야 일치합니다.
- 한 커밋의 토큰은 연달아 추가되므로 `bucket[-1]`만 확인해도 중복을 막을 수 있습니다.
- (선택) `"login,"`처럼 문장부호가 붙은 토큰은 `"login"`으로 검색되지 않습니다. `strip(".,!?\"'")`을 추가로 적용할지 정하고 README에 남기세요.
- (선택) `SEARCH "login feature"`처럼 여러 단어가 들어오면 각 단어의 목록을 **교집합**하면 됩니다.

### Step 6. 그래프 알고리즘 (`graph.py`)

모든 그래프 함수는 `commits: dict[str, Commit]`를 받는 순수 함수로 만듭니다.

#### 6-1. 자식 목록 만들기 (공통 도우미)

커밋은 부모만 알고 있으므로 아래 방향(자식)으로 가려면 역방향 인접 리스트가 필요합니다.

```python
def build_children(commits: dict[str, Commit]) -> dict[str, list[str]]:
    """parent hash → child hash 목록. O(V + E)"""
    children: dict[str, list[str]] = {h: [] for h in commits}
    for h, c in commits.items():
        for p in c.parents:
            children[p].append(h)
    return children
```

#### 6-2. LOG: 위상 정렬 (Kahn 알고리즘)

부모가 먼저 출력되어야 하므로, **진입 차수 = 부모 수**로 놓고 진입 차수가 0인 커밋부터 꺼냅니다.

```python
def topological_order(commits: dict[str, Commit]) -> list[str]:
    """부모가 항상 자식보다 먼저 오는 순서. 준비된 커밋이 여럿이면 생성 순서(seq)가 빠른 것부터.

    시간복잡도: O(V + E) + 준비 목록 선택 비용(선형 탐색 시 최악 O(V^2))
    """
    children = build_children(commits)
    remaining = {h: len(set(c.parents)) for h, c in commits.items()}
    ready = [h for h, n in remaining.items() if n == 0]   # 루트 커밋들
    order: list[str] = []
    while ready:
        current = _pop_min_seq(ready, commits)            # 결정적(deterministic) 출력을 위해
        order.append(current)
        for child in children[current]:
            remaining[child] -= 1
            if remaining[child] == 0:
                ready.append(child)
    if len(order) != len(commits):
        raise ValueError("cycle detected")                # DAG라면 절대 발생하지 않음
    return order


def _pop_min_seq(ready: list[str], commits: dict[str, Commit]) -> str:
    best = 0
    for i in range(1, len(ready)):
        if commits[ready[i]].seq < commits[ready[best]].seq:
            best = i
    return ready.pop(best)
```

> `remaining`은 함수 안에서만 쓰는 지역 작업 공간입니다. 입력인 `commits`는 바꾸지 않습니다.

> 참고: Mini Git에서는 부모가 항상 먼저 생성되므로 **생성 순서 자체가 이미 하나의 위상 순서**입니다. 그래도 미션의 학습 목표는 위상 정렬이므로 Kahn 알고리즘을 직접 구현하고, 이 관찰은 평가 때 덧붙여 설명하면 좋습니다.

#### 6-3. PATH: 무방향 BFS 최단 경로 + 사전순 최소 경로

요구사항을 정리하면 다음과 같습니다.

1. 부모-자식 간선을 **무방향**으로 본다 → 이웃 = `parents + children`
2. 간선 수가 최소인 경로 → **BFS**
3. 최단 경로가 여럿이면 `"h1->h2->..."` 문자열이 사전순으로 가장 작은 것

모든 최단 경로를 나열하면 경로 수가 지수적으로 늘어날 수 있습니다. 대신 **목표 지점에서 BFS로 거리를 구한 뒤, 시작점부터 탐욕적으로** 걸어가면 됩니다.

```python
from collections import deque


def shortest_path(commits: dict[str, Commit], start: str, goal: str) -> list[str] | None:
    """무방향 최단 경로 중 사전순 최소. 없으면 None. O(V + E)"""
    children = build_children(commits)

    def neighbors(h: str) -> list[str]:
        return list(commits[h].parents) + children[h]

    # 1) goal에서 BFS → 각 노드의 goal까지 거리
    dist = {goal: 0}
    queue = deque([goal])
    while queue:
        cur = queue.popleft()
        for nxt in neighbors(cur):
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    if start not in dist:
        return None                       # → "No path"

    # 2) start부터 "거리가 1 줄어드는 이웃 중 hash가 가장 작은 것"을 골라 전진
    path = [start]
    cur = start
    while cur != goal:
        best = None
        for nxt in neighbors(cur):
            if dist.get(nxt) == dist[cur] - 1 and (best is None or nxt < best):
                best = nxt
        cur = best
        path.append(cur)
    return path
```

**탐욕 선택이 정답인 이유**: 모든 후보 경로는 같은 `start`로 시작하고 길이도 같습니다. 문자열 비교는 앞에서부터 하므로 **첫 번째로 달라지는 칸**에서 승부가 납니다. 그 칸에서 가장 작은 hash를 고르면 그 경로가 이깁니다. 거리가 정확히 1씩 줄어드는 이웃만 고르므로 최단성도 유지됩니다.

> hash 길이가 서로 다를 때(`"ab"` vs `"abc"`)에도 결과는 같습니다. `"ab->"`와 `"abc"`를 비교하면 `'-'`(0x2D)가 영숫자보다 작으므로 `"ab"`가 이기는데, 이는 hash 문자열끼리 비교한 결과와 일치합니다.

출력 예: `Path: a1b2c3 -> g7h8i9`

**`No path`가 실제로 나오는 경우**: 루트 커밋이 하나뿐이면 모든 커밋이 연결되어 있어 경로가 항상 있습니다. 루트가 둘 이상이어야 끊어진 그래프가 생기는데, 예를 들어 **첫 커밋 전에 브랜치를 만들면** 됩니다.

```text
init "Alice"
branch orphan          # main도 orphan도 아직 커밋 없음(None)
commit "A on main"     # 루트 1
switch orphan
commit "B on orphan"   # 루트 2 (부모 없음)
path <A> <B>           # → No path
```

#### 6-4. ANCESTORS: 부모 방향 BFS/DFS

```python
def ancestors(commits: dict[str, Commit], start: str) -> list[str]:
    """start에서 parents를 따라 도달 가능한 모든 커밋(자기 자신 제외). O(V + E)"""
    visited: set[str] = set()
    order: list[str] = []
    queue = deque(commits[start].parents)
    while queue:
        h = queue.popleft()
        if h in visited:                 # merge가 있으면 같은 조상에 여러 길로 도달 → 중복 방지
            continue
        visited.add(h)
        order.append(h)
        queue.extend(commits[h].parents)
    return order
```

`visited`가 없으면 merge 커밋이 만든 다이아몬드 모양에서 같은 조상이 여러 번 출력됩니다.

### Step 7. 파서 (`parser.py`)

따옴표 처리는 표준 라이브러리 `shlex`가 가장 간단합니다.

```python
import shlex


def parse(line: str) -> tuple[str, list[str]]:
    """'COMMIT "Add login"' → ('commit', ['Add login']). 따옴표가 짝이 안 맞으면 ValueError."""
    tokens = shlex.split(line)
    if not tokens:
        return "", []
    return tokens[0].lower(), tokens[1:]           # 명령어는 대소문자 구분 X
```

- `SEARCH --author="Bob Kim"` → `['--author=Bob Kim']`처럼 shlex가 따옴표를 알아서 벗겨 줍니다.
- 옵션은 `arg.startswith("--author=")`로 판별하고, `=` 뒤의 값을 꺼냅니다.
- `--sort-by=` 값이 `date`나 `author`가 아니면 `Invalid args`를 출력합니다.
- 인자 개수가 맞지 않으면 `Invalid args`를 출력합니다. 예를 들어 따옴표 없이 `commit Add login`을 입력하면 인자가 2개가 되므로 에러로 처리하는 것이 명세에 가장 충실합니다. 단어를 공백으로 이어 붙여 허용하는 방식도 가능하지만, 어느 쪽을 택했는지 README에 적어 두세요.

### Step 8. 명령 처리 + 출력 (`commands.py`)

에러 메시지는 상수로 모아 두면 일관성을 지키기 쉽습니다.

```python
INVALID_ARGS = "Invalid args"
UNKNOWN_BRANCH = "Unknown branch: {}"
UNKNOWN_COMMIT = "Unknown commit: {}"
UNKNOWN_COMMAND = "Unknown command: {}"
NOT_INITIALIZED = "Not initialized. Run: init <user_name>"
```

| 상황 | 출력 |
| --- | --- |
| `init` 전에 다른 명령 | `Not initialized. Run: init <user_name>` |
| 없는 명령 | `Unknown command: foo` |
| 인자 개수 틀림 / 따옴표 짝 안 맞음 / 잘못된 옵션 | `Invalid args` |
| 없는 브랜치로 SWITCH | `Unknown branch: dev` |
| 이미 있는 브랜치 생성 | `Branch already exists: dev` |
| 없는 hash로 PATH/ANCESTORS | `Unknown commit: zzz` |
| 커밋이 없는데 LOG | `No commits yet` |
| 검색 결과 없음 | `Found 0 commits` |

명령 실행 함수는 **출력할 문자열을 반환**하고, 실제 `print`는 REPL에서만 하게 만드세요. 그러면 테스트에서 반환값만 비교하면 됩니다.

```python
def execute(state: Session, line: str) -> str:
    """한 줄을 실행하고 출력할 문자열을 반환한다."""
    try:
        name, args = parse(line)
    except ValueError:
        return INVALID_ARGS
    handler = HANDLERS.get(name)
    if handler is None:
        return UNKNOWN_COMMAND.format(name)
    return handler(state, args)
```

LOG 출력 포맷 예시:

```text
commit a1b2c3d (Alice, 2024-01-15 09:00:00) [main]
Initial commit
```

timestamp는 `c.timestamp.strftime("%Y-%m-%d %H:%M:%S")`로 출력합니다.

### Step 9. REPL (`main.py`)

```python
def main() -> None:
    """mini-git> 프롬프트에서 명령을 반복 처리한다. exit/quit로 종료."""
    session = Session()
    while True:
        try:
            line = input("mini-git> ").strip()
        except (EOFError, KeyboardInterrupt):   # Ctrl+D / Ctrl+C
            print()
            break
        if not line:
            continue
        if line.lower() in ("exit", "quit"):
            break
        print(execute(session, line))


if __name__ == "__main__":
    main()
```

---

## 4. 보너스 과제

### 4-1. MERGE

```text
merge <branch_name>
```

1. 대상 브랜치가 없으면 `Unknown branch: <name>`
2. 대상 HEAD == 현재 HEAD, 또는 대상이 현재의 조상이면 → `Already up to date.`
3. 그 외에는 `parents = (현재 HEAD, 대상 HEAD)`인 커밋을 생성한다. 메시지 예: `Merge branch 'feature' into main`
4. 역색인을 갱신하고 현재 브랜치를 새 커밋으로 이동한다.

merge 커밋이 생기면 그래프가 트리가 아니라 **DAG**가 됩니다. 이 상태에서 `log`(위상 정렬), `ancestors`(visited 중복 방지), `path`(우회 경로)가 모두 올바르게 동작하는지 테스트하세요.

### 4-2. DIFF (LCS 기반)

```text
diff <file1> <file2>
```

1. 두 파일을 `splitlines()`로 읽는다. `FileNotFoundError`가 나면 `File not found: <path>`를 출력한다.
2. **LCS(최장 공통 부분수열)** DP 표 `dp[i][j]`를 채운다. 시간·공간 모두 `O(n·m)`.
3. 표를 역추적하면서 공통 줄은 `"  "`, 삭제된 줄은 `"- "`, 추가된 줄은 `"+ "`를 붙여 출력한다.

```text
  line 1
- old line
+ new line
  line 3
```

### 4-3. 정렬 성능 비교

```text
bench   (또는 python benchmark.py)
```

- 병합 정렬(`O(n log n)`, 안정), 퀵 정렬(평균 `O(n log n)`, 최악 `O(n²)`, 불안정), 삽입 정렬(`O(n²)`, 안정) 중 2개 이상을 구현한다.
- `random`으로 크기 100 / 1,000 / 5,000짜리 입력을 만들고 `time.perf_counter()`로 측정한다.
- 이미 정렬된 입력도 함께 측정하면 퀵 정렬(첫 원소를 피벗으로 쓸 때)의 최악 사례와 삽입 정렬의 최선 사례(`O(n)`)가 잘 드러난다.
- 결과 표를 README에 붙인다.

---

## 5. 테스트 계획

| 파일 | 검증할 것 |
| --- | --- |
| `test_sorting.py` | 빈 리스트, 1개, 역순, 중복 값의 **안정성**(같은 키의 원래 순서 유지), 원본 불변 |
| `test_index.py` | 대소문자 무시, 같은 단어 반복 시 중복 없음, 없는 키워드 → 빈 목록 |
| `test_graph.py` | 위상 순서에서 모든 간선이 `부모 < 자식`, 최단 경로 길이, **사전순 동률 처리**, `No path`, merge 다이아몬드의 조상 중복 없음 |
| `test_cli.py` | 명령 대소문자, 따옴표 인자, 모든 에러 메시지, 결과 예시 시나리오 전체 |

위상 정렬은 다음처럼 성질로 검사하면 출력 순서가 바뀌어도 테스트가 깨지지 않습니다.

```python
position = {h: i for i, h in enumerate(order)}
for h, c in commits.items():
    for p in c.parents:
        assert position[p] < position[h]
```

시간에 의존하는 테스트는 `timestamp`를 직접 넣을 수 있게 만들어 두세요(예: `commit(message, now=None)`). 그래야 `--sort-by=date` 결과를 고정된 값으로 검증할 수 있습니다.

```bash
python -m unittest discover -s tests -v
```

---

## 6. README.md에 꼭 넣을 것

1. 실행 방법: `python main.py` (Python 3.10+)
2. 명령어 목록과 예시 (보너스·확장 명령 포함)
3. 설계 결정
   - hash 생성 방식과 유일성 보장 방법
   - LOG 동률 처리 규칙 (준비된 커밋이 여럿일 때 생성 순서)
   - `--sort-by` 동률 처리 규칙
   - 따옴표 없이 여러 단어를 입력했을 때의 처리 방식
4. 알고리즘별 시간복잡도 표 (`02_LEARNING.md` 9장 참고)
5. 테스트 실행 방법
6. (보너스) 정렬 벤치마크 결과

---

## 7. 최종 체크리스트

- [ ] `grep -rn "sorted(\|\.sort(" .` 결과가 비어 있다
- [ ] 명령어 대소문자를 구분하지 않는다 (`INIT`, `init`, `Init`)
- [ ] 공백이 들어간 따옴표 인자가 하나의 인자로 처리된다
- [ ] 결과 예시(B5-2.md 8장) 시나리오가 그대로 재현된다
- [ ] `log` 출력에서 부모가 항상 자식보다 먼저 나온다
- [ ] `path`: 동률 시 사전순 최소 경로가 나오고, 연결되지 않은 커밋은 `No path`
- [ ] `ancestors`: merge 이후에도 중복 없이 빠짐없이 출력된다
- [ ] `search`가 전체 순회가 아니라 역색인 조회로 동작한다
- [ ] 에러 메시지: `Invalid args`, `Unknown branch: x`, `Unknown commit: x`
- [ ] `exit`, `quit`, Ctrl+D 모두 정상 종료된다
- [ ] 주요 함수/클래스에 docstring이 있다
- [ ] `main.py` + `README.md`가 있다
