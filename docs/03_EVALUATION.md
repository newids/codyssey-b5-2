# Mini Git 평가 대비 답변

평가 때 받을 만한 질문에 대한 **간단 명료한 답변**과 시연 시나리오를 모았습니다. 개념을 더 자세히 보려면 `02_LEARNING.md`를 참고하세요.

---

## 1. 과제 목표별 핵심 답변

### Q1. Git 커밋 구조는 왜 DAG인가요?

> 커밋은 자식이 부모를 가리키는 **방향 그래프**입니다. 부모는 항상 이미 존재하는 커밋이고 커밋은 불변이라 나중 커밋을 과거 커밋의 부모로 넣을 수 없으므로 **사이클이 생기지 않습니다**. 그리고 merge 커밋은 부모가 2개라서 트리가 아니라 **DAG**입니다.

### Q2. 부모가 먼저 출력되는 로그는 어떻게 만들었나요?

> **위상 정렬(Kahn 알고리즘)** 을 썼습니다. 각 커밋의 진입 차수를 부모 수로 두고, 0인 루트부터 출력합니다. 출력한 커밋의 자식들은 진입 차수를 1씩 줄이고, 0이 되면 준비 목록에 넣습니다. 준비된 커밋이 여럿이면 생성 순서가 빠른 것부터 꺼내서 출력을 고정했습니다. 준비 목록이 직접 구현한 최소 힙이라 시간복잡도는 `O((V + E) log V)`입니다.

### Q3. 두 커밋 사이 최단 경로는 어떻게 찾나요?

> 부모-자식 간선을 **무방향**으로 보고 **BFS**를 돌립니다. 간선 가중치가 모두 같으므로 BFS가 처음 도달한 거리가 최단 거리입니다. 최단 경로가 여럿이면 목표에서 BFS로 거리를 먼저 구한 뒤, 시작점에서 **거리가 1 줄어드는 이웃 중 hash가 가장 작은 것**을 차례로 골라 사전순 최소 경로를 만듭니다. 연결되어 있지 않으면 `No path`를 출력합니다. `O(V + E)`입니다.

### Q4. 특정 커밋의 모든 조상은 어떻게 찾나요?

> 부모 방향으로 **BFS**를 하고 **visited 집합**으로 중복을 막습니다. merge가 있으면 같은 조상에 여러 경로로 닿기 때문에 visited가 꼭 필요합니다. `O(V + E)`입니다.

### Q5. 어떤 정렬을 구현했고, 복잡도와 안정성은?

> **병합 정렬**을 구현했습니다. 평균과 최악 모두 `O(n log n)`이고 추가 공간은 `O(n)`이며, **안정 정렬**입니다. 병합할 때 값이 같으면(`<=`) 왼쪽 원소를 먼저 가져가서 원래 순서를 유지합니다. 비교 기준은 `key` 함수로 받아서 date와 author 정렬을 같은 함수로 처리합니다.

### Q6. 역색인은 무엇이고 왜 빠른가요?

> 커밋→단어가 아니라 **단어→커밋 목록**으로 저장하는 구조입니다. 커밋할 때 메시지를 공백으로 나누고 소문자로 바꿔 색인에 넣습니다. 순회 검색은 모든 커밋 메시지를 보므로 `O(N × L)`이지만, 역색인은 해시맵 조회 `O(1)`에 결과 k개 출력 `O(k)`만 듭니다. 대신 커밋할 때 색인을 갱신하는 비용과 추가 메모리가 듭니다.

---

## 2. 예상 꼬리 질문

| 질문 | 답변 |
| --- | --- |
| 커밋 hash 유일성은 어떻게 보장하나요? | 생성 순번(seq)을 섞어 SHA-1을 만들고, 앞 7자리가 이미 있으면 길이를 늘립니다. (또는: 증가 카운터라서 구조적으로 중복이 불가능합니다.) |
| hash로 커밋을 빨리 찾는 방법은? | `dict[hash, Commit]`, 평균 `O(1)` 조회입니다. |
| 브랜치는 어떻게 구현했나요? | `dict[브랜치명, 커밋 hash]`입니다. 브랜치는 커밋을 가리키는 이름표일 뿐이라 생성 비용이 `O(1)`입니다. |
| HEAD는 무엇을 가리키나요? | 현재 **브랜치 이름**을 가리키고, 브랜치가 커밋을 가리킵니다. 커밋하면 현재 브랜치의 이름표가 새 커밋으로 이동합니다. |
| 위상 정렬 결과가 하나뿐인가요? | 아닙니다. 형제 커밋끼리는 순서가 자유라 여러 답이 있습니다. 그래서 생성 순서로 동률을 처리했습니다. |
| 사실 생성 순서만으로도 되지 않나요? | 맞습니다. 부모가 항상 먼저 생성되므로 생성 순서 자체가 위상 순서입니다. 다만 그래프를 외부에서 받거나 순서가 섞이는 경우에도 동작하도록 Kahn 알고리즘으로 구현했습니다. |
| 위상 정렬로 사이클을 검출할 수 있나요? | 네. 출력된 노드 수가 전체보다 적으면 사이클이 있는 것입니다. |
| 최단 경로에 DFS를 쓰면 안 되나요? | DFS는 처음 찾은 경로가 최단이라는 보장이 없습니다. 가중치가 없는 그래프의 최단 경로는 BFS입니다. |
| 왜 무방향으로 보나요? | 형제 브랜치의 커밋은 방향 그래프에서는 서로 도달할 수 없습니다. 공통 조상을 거쳐 가는 "거리"를 재려면 무방향이어야 합니다. |
| 사전순 최소를 탐욕으로 골라도 되는 이유는? | 후보 경로는 시작점과 길이가 같고, 문자열은 앞에서부터 비교합니다. 첫 번째로 달라지는 칸에서 가장 작은 hash를 고르면 그 경로가 이기고, 거리가 1씩 줄어드는 이웃만 골랐으므로 최단성도 유지됩니다. |
| `No path`는 언제 나오나요? | 루트가 둘 이상일 때입니다. 예를 들어 첫 커밋 전에 브랜치를 만들고 각 브랜치에서 커밋하면 연결되지 않은 두 그래프가 생깁니다. |
| 조상 탐색에서 visited가 없으면? | merge 다이아몬드에서 같은 조상이 중복 출력되고, 경로 수만큼 탐색량이 늘어납니다. |
| 재귀 DFS의 문제는? | 커밋이 많으면 Python 재귀 한도(기본 1000)에 걸립니다. 그래서 큐나 스택으로 반복 구현했습니다. |
| 퀵 정렬 대신 병합 정렬을 고른 이유는? | 최악에도 `O(n log n)`이고 안정 정렬이라 동률 처리가 쉽습니다. 퀵 정렬은 최악 `O(n²)`이고 불안정합니다. |
| 안정 정렬이 왜 중요한가요? | author로 정렬할 때 같은 작성자의 커밋이 원래(시간) 순서를 유지합니다. 정렬을 여러 번 겹쳐 적용할 수도 있습니다. |
| 정렬 동률 규칙은? | date: `(timestamp, seq)`, author: `(author 소문자, timestamp, seq)` 튜플 키를 씁니다. |
| 같은 단어가 두 번 나오면? | 한 커밋의 토큰은 연달아 추가되므로, 목록의 마지막 hash와 같으면 추가하지 않습니다. |
| `SEARCH Login`도 찾아지나요? | 색인할 때와 검색할 때 모두 `lower()`로 정규화하므로 찾아집니다. |
| 역색인의 단점은? | 쓰기 비용과 메모리가 늘어납니다. 커밋 메시지를 수정하거나 삭제하면 색인도 함께 고쳐야 합니다(Mini Git은 커밋이 불변이라 해당 없음). |
| 따옴표는 어떻게 처리했나요? | `shlex.split`을 썼습니다. 따옴표 짝이 맞지 않아 `ValueError`가 나면 `Invalid args`를 출력합니다. |
| `sorted()`를 안 쓴 걸 어떻게 확인하나요? | `grep -rn "sorted(\|\.sort(" .` 결과가 비어 있습니다. |
| 테스트는 어떻게 했나요? | `unittest`로 정렬·색인·그래프 단위 테스트와 CLI 시나리오 테스트를 작성했습니다. 위상 정렬은 "모든 간선에서 부모 위치 < 자식 위치"라는 성질로 검증합니다. |

---

## 3. 시연 시나리오

### 3-1. 기본 (결과 예시 재현)

```text
mini-git> init "Alice"
mini-git> commit "Initial commit"
mini-git> branch feature
mini-git> switch feature
mini-git> commit "Add login feature"
mini-git> switch main
mini-git> commit "Add payment feature"
mini-git> log                          ← 부모(Initial)가 맨 앞
mini-git> path <login> <payment>       ← login -> initial -> payment (무방향, 길이 2)
mini-git> ancestors <payment>          ← Initial commit
mini-git> search "LOGIN"               ← 대소문자 무시, 1건
mini-git> log --sort-by=date
```

### 3-2. 여러 작성자와 정렬 (확장 명령 `USER`를 만든 경우)

```text
mini-git> user "Bob"
mini-git> commit "Fix login bug"
mini-git> search --author=Bob
mini-git> search login                 ← 2건
mini-git> log --sort-by=author         ← Alice 커밋들(시간순) → Bob
```

### 3-3. 에러 처리

```text
mini-git> COMMIT "unclosed            → Invalid args
mini-git> switch nope                 → Unknown branch: nope
mini-git> ancestors zzzz              → Unknown commit: zzzz
mini-git> log --sort-by=size          → Invalid args
mini-git> foo                         → Unknown command: foo
mini-git> quit                        → 종료
```

### 3-4. No path

```text
mini-git> init "Alice"
mini-git> branch orphan
mini-git> commit "A"
mini-git> switch orphan
mini-git> commit "B"
mini-git> path <A> <B>                → No path
```

### 3-5. 보너스 (구현했다면)

```text
mini-git> switch main
mini-git> merge feature               ← 부모 2개짜리 커밋 생성
mini-git> ancestors <merge>           ← 조상이 중복 없이 출력
mini-git> log                         ← merge 커밋이 두 부모보다 뒤에 출력
mini-git> diff a.txt b.txt            ← +, -, 공통 줄 구분
```

---

## 4. 복잡도 한 장 요약

| 명령 | 자료구조 / 알고리즘 | 시간 |
| --- | --- | --- |
| COMMIT | dict 삽입 + 역색인 갱신 | `O(L)` |
| BRANCH / SWITCH | dict | `O(1)` |
| LOG | Kahn 위상 정렬 + 최소 힙 | `O((V + E) log V)` |
| LOG --sort-by | 병합 정렬 (안정) | `O(N log N)` |
| PATH | 무방향 BFS + 탐욕 선택 | `O(V + E)` |
| ANCESTORS | BFS + visited | `O(V + E)` |
| SEARCH | 역색인 (해시맵) | `O(1 + k)` |

---

## 5. 제출 전 체크리스트

- [ ] `python main.py`로 실행된다 (Python 3.10+)
- [ ] `main.py` + `README.md`가 있다
- [ ] `sorted()`, `.sort()`를 쓰지 않았다
- [ ] 그래프 라이브러리를 쓰지 않았다
- [ ] 정렬·탐색·인덱싱 로직이 별도 모듈/함수로 분리되어 있다
- [ ] 주요 함수/클래스에 docstring이 있다
- [ ] 결과 예시 시나리오가 재현된다
- [ ] 에러 메시지 3종(`Invalid args`, `Unknown branch: x`, `Unknown commit: x`)이 출력된다
- [ ] README에 설계 결정(hash 방식, 동률 규칙, 확장 명령)과 복잡도가 적혀 있다
- [ ] 테스트가 모두 통과한다
