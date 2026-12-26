# Mini Git

커밋 그래프(DAG), 역색인, 정렬 알고리즘을 직접 구현한 CLI 기반 Mini Git입니다. (B5-2 미션)

파일 내용은 추적하지 않고 **커밋 메타데이터(hash, message, author, timestamp, parents)** 만 메모리에서 관리합니다.

## 실행

```bash
python main.py                      # Python 3.10 이상, 외부 패키지 없음
python main.py < demo/01_basic.txt  # 시나리오 파일로 시연 (명령도 함께 출력됨)
bash demo/run_all.sh                # 모든 시연 시나리오 실행
python -m unittest discover -s tests -t . -v   # 테스트 (63개)
```

## 시연 재생기

온라인: <https://newids.github.io/codyssey-b5-2/> (`main`에 푸시하면 테스트를 통과한 뒤 자동 배포)

`demo/player/index.html`을 브라우저로 열면 `demo/0*.txt`의 명령이 실행되면서 커밋 그래프, 브랜치, 역색인, BFS 큐, 위상 정렬 준비 목록이 바뀌는 과정을 한 단계씩 볼 수 있습니다. 서버나 설치가 필요 없는 파일 하나이고, 인터넷이 없으면 글꼴만 기본 글꼴로 바뀝니다.

```bash
open demo/player/index.html              # macOS (Windows는 start, Linux는 xdg-open)
python3 demo/player/build_motion.py      # 엔진, 시나리오, 템플릿을 고친 뒤 다시 만들기
```

| 조작 | 동작 |
| --- | --- |
| 스페이스 | 재생 / 일시 정지 |
| ← → | 이전 / 다음 단계 |
| Enter | 다음 명령 |
| `명령마다 멈춤` 버튼 | 명령 하나가 끝날 때마다 멈춤. 질문을 받으며 진행할 때 사용 |
| 아래쪽 장 버튼, 주소 끝의 `#e1-4` | 평가 항목으로 바로 이동 |

화면의 상태와 출력은 실제 엔진을 실행한 기록입니다. 시각은 15분씩 가는 가짜 시계를 쓰고, `bench`의 실행 시간은 한 번 측정해 둔 값입니다. 시나리오 파일에 명령을 더하면 `demo/player/scenario.py`의 장 구성도 고쳐야 합니다.

## 수행 과정 영상

[walkthrough.mp4](https://newids.github.io/codyssey-b5-2/video/walkthrough.mp4)는 `docs/01_GUIDE.md`의 Step 1~9를 순서대로 쌓고 실행 결과, 보너스, 테스트까지 보여 주는 3분 모션 그래픽입니다. 한국어 나레이션, 배경 음악, 효과음이 들어 있습니다. 영상 플레이어 [index.html](https://newids.github.io/codyssey-b5-2/video/)에서는 같은 화면을 소리 없이, 재생 위치를 옮겨 가며 볼 수 있습니다.

```bash
python3 demo/video/build_film.py      # 엔진을 실행해 index.html을 다시 만들기
python3 demo/video/render_film.py     # mp4로 녹화 (playwright의 chromium, numpy, supertonic, ffmpeg 필요)
python3 demo/video/render_film.py --sound  # 화면은 두고 소리만 다시 입히기
```

mp4는 저장소에 넣지 않습니다. `main`에 푸시하면 GitHub Actions가 녹화해 위 주소에 올리고, 화면, 원고, 녹화 코드가 바뀌지 않았으면 전에 녹화한 파일을 다시 씁니다.

hash, 출력, 정렬 순서, 체크리스트 결과는 엔진을 실행해 얻은 값이고, `bench`의 실행 시간은 시연 재생기와 같은 측정값입니다. 카드에 보이는 코드와 모듈 연결도 `mini_git/` 소스에서 읽습니다.

| 소리 | 만드는 방법 | 파일 |
| --- | --- | --- |
| 나레이션 | 원고를 [Supertonic 3](https://huggingface.co/Supertone/supertonic-3)(OpenRAIL-M)가 읽음. **AI가 만든 합성 음성** | `narration.json`, `sound.py` |
| 효과음 | 장면의 시각 상수에서 시각표를 만들고 파형을 직접 합성 | `cues.js`, `synth.py` |
| 배경 음악 | 96 BPM, D장조 화음을 직접 합성. 말하는 동안 작아짐 | `synth.py` |

문장이 다음 문장이나 장면 끝을 넘으면 녹화가 오류로 멈춥니다. 이때는 `narration.json`의 문장이나 시각을 고칩니다.

움직임은 [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)(Apache-2.0)의 레시피를 참고해 SVG로 새로 구현했습니다.

| 장면 | 참고한 레시피 | 파일 |
| --- | --- | --- |
| 제목: 고쳐 쓰는 부제 | typewriter-moves | `relay_scenes.js` |
| 제약: 코드 카드와 낱말이 한 칸씩 교대 | word-relay-filmstrip | `relay_scenes.js` |
| Step 4: 같은 작성자 카드를 한 장씩 들기 | element-body-moves | `build_scenes.js` |
| Step 8: 뒤집혀 모듈 5개와 연결되는 허브 | integration-hub-map | `hub_scene.js` |
| 실행: 빛을 거두는 입력창 | glass-pill-dictation-typing | `tour_scenes.js` |
| 출력 살펴보기: 저공 비행 | graze-face-tour | `tour_scenes.js` |
| 검증: 쌓이는 테스트 카드 | list-stack-press | `tour_scenes.js` |
| 마무리: 끝 낱말 롤러 | vertical-word-roll-blur-cycle | `relay_scenes.js` |

## 평가 답변 영상

[evaluation.mp4](https://newids.github.io/codyssey-b5-2/evaluation/evaluation.mp4)는 `B5-2 평가문항.md`의 질문 20개를 하나씩 보여 주고 코드와 실행 결과로 답하는 8분 20초 모션 그래픽입니다. 영상 플레이어 [index.html](https://newids.github.io/codyssey-b5-2/evaluation/)에서는 질문별로 이동하면서 답변과 근거 파일을 글로도 볼 수 있습니다. 주소 끝에 `#3-2`처럼 붙이면 그 질문에서 시작합니다.

```bash
python3 demo/evaluation/build_evaluation.py           # stage.html(녹화용 화면)과 index.html(플레이어) 다시 만들기
python3 demo/evaluation/render_evaluation.py --voice  # 대본(answers.py)을 고친 뒤 음성 길이 다시 재기
python3 demo/evaluation/render_evaluation.py          # mp4로 녹화 (필요한 도구는 위 영상과 같음)
python3 -m unittest discover -s demo/evaluation       # 질문 원문, 대본, 숫자, 링크 확인 (9개)
```

화면의 hash, 경로, 정렬 결과, 횟수는 실제 엔진을 실행한 값입니다. 정렬 시간(ms)은 한 번 측정해 둔 값이고, 일부러 만든 예와 설명용 예시는 화면에 그렇게 적었습니다. mp4는 위 영상처럼 배포할 때 녹화합니다. 나레이션은 AI 합성 음성입니다.

이 영상의 움직임도 video-shotcraft의 element-body-moves, glass-pill-dictation-typing, graze-face-tour, integration-hub-map, list-stack-press, typewriter-moves, vertical-word-roll-blur-cycle, word-relay-filmstrip을 참고해 새로 구현했습니다.

## 명령어

명령어는 대소문자를 구분하지 않습니다. 공백이 들어간 인자는 따옴표로 감쌉니다(`commit "Add login feature"`).

| 명령 | 동작 |
| --- | --- |
| `init <user_name>` | 저장소 초기화, `main` 브랜치 생성, HEAD → main, 현재 사용자 설정 |
| `branch <name>` | 현재 HEAD 커밋을 가리키는 브랜치 생성 |
| `switch <name>` | HEAD를 해당 브랜치로 이동 |
| `commit <message>` | 현재 HEAD를 부모로 커밋 생성, 역색인 갱신 |
| `log` | 부모가 항상 자식보다 먼저 나오는 위상 정렬 순서 |
| `log --sort-by=date\|author` | 직접 구현한 안정 병합 정렬로 정렬 |
| `path <hash1> <hash2>` | 무방향 최단 경로(사전순 최소), 없으면 `No path` |
| `ancestors <hash>` | 도달 가능한 모든 조상 (가까운 순) |
| `search <keyword>` | 키워드 역색인 검색 (여러 단어면 AND) |
| `search --author=<name>` | 작성자 역색인 검색 |
| `status` | 현재 브랜치 / HEAD 커밋 / 사용자 / 브랜치 목록 (확장) |
| `user <name>` | 저장소를 유지한 채 현재 작성자 변경 (확장, 여러 작성자 시연용) |
| `merge <branch>` | 부모가 2개인 merge 커밋 생성 (보너스) |
| `diff <file1> <file2>` | LCS 기반 줄 단위 비교 (보너스) |
| `bench` | 정렬 알고리즘 3종 실행 시간 비교 (보너스) |
| `help`, `exit`, `quit` | 도움말 / 종료 (Ctrl+D도 종료) |

### 실행 예시

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice

mini-git> commit "Initial commit"
[main 05123e5] Initial commit

mini-git> branch feature
Created branch: feature

mini-git> switch feature
Switched to branch: feature

mini-git> commit "Add login feature"
[feature 806ef5d] Add login feature

mini-git> switch main
Switched to branch: main

mini-git> commit "Add payment feature"
[main 56701b8] Add payment feature

mini-git> log
commit 05123e5 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
commit 806ef5d (Alice, 2024-01-15 09:15:00) [feature] <- 05123e5
Add login feature
commit 56701b8 (Alice, 2024-01-15 09:30:00) [main] <- 05123e5
Add payment feature

mini-git> path 806ef5d 56701b8
Path: 806ef5d -> 05123e5 -> 56701b8

mini-git> search "LOGIN"
Found 1 commit:
- 806ef5d: Add login feature (Alice)
```

시각은 실제 실행 시각으로 찍힙니다(위 예시는 설명용 시각). LOG 한 항목은 `commit <hash> (<author>, <timestamp>) [생성 브랜치] <- <부모 hash들>` 다음 줄에 메시지입니다.

### 에러 메시지

| 상황 | 출력 |
| --- | --- |
| 인자 개수 오류, 따옴표 짝 불일치, 잘못된 옵션 | `Invalid args` |
| 없는 브랜치 | `Unknown branch: <name>` |
| 없는 커밋 hash | `Unknown commit: <hash>` |
| 이미 있는 브랜치 | `Branch already exists: <name>` |
| 없는 명령 | `Unknown command: <name>` |
| `init` 전 명령 | `Not initialized. Run: init <user_name>` |

## 구조

```text
main.py                    REPL (입력 → execute → print)
mini_git/
  commit.py                Commit(frozen dataclass), make_hash
  repository.py            커밋 저장소·브랜치·HEAD·사용자·역색인 (상태 + 조율)
  graph.py                 build_children, bfs_distances, topological_order, shortest_path, ancestors
  min_heap.py              직접 구현한 이진 최소 힙 (위상 정렬 준비 목록)
  sorting.py               merge_sort(사용), quick_sort, insertion_sort(비교용)
  inverted_index.py        InvertedIndex, tokenize, intersect
  parser.py                shlex 기반 파서, --key=value 옵션
  commands.py              명령 핸들러, 출력 포맷, 에러 메시지
  diff.py / benchmark.py   보너스
tests/                     unittest 63개 (단위 + CLI 통합 + REPL + 시연 재생기와 영상)
demo/                      시연 시나리오 5개 + run_all.sh
  player/                  시연 재생기 (index.html, 생성기, 템플릿)
  video/                   수행 과정 영상 (플레이어 index.html, 생성기, 녹화기. walkthrough.mp4는 배포할 때 녹화)
  evaluation/              평가 답변 영상 (플레이어 index.html, 대본, 생성기, 녹화기, 테스트. evaluation.mp4는 배포할 때 녹화)
docs/                      수행 가이드, 학습 정리, 평가 답변서
```

## 설계 결정

| 항목 | 결정 |
| --- | --- |
| 커밋 저장소 | `dict[hash, Commit]`, 평균 O(1) 조회. 커밋은 `frozen=True`로 불변 |
| HEAD | 브랜치 **이름**을 가리킴 (HEAD → branch → commit). 브랜치는 `dict[name, hash \| None]` |
| hash 생성 | `sha1(f"{seq}\|{author}\|{message}")` 앞 7자리. seq가 매번 달라 중복이 사실상 없고, 앞 7자리가 이미 있으면 길이를 1씩 늘려 **중복을 보장적으로 차단**. 시각을 넣지 않아 같은 입력이면 같은 hash(재현 가능한 시연·테스트) |
| 역색인 갱신 시점 | 커밋 생성 직후 즉시(쓰기 시 색인). 토큰 = `message.split()` + `lower()`. 작성자도 소문자 키 |
| 중복 토큰 | `"fix fix bug"`처럼 반복돼도 posting 목록 끝이 같은 hash면 추가하지 않음 |
| LOG 순서 | Kahn 위상 정렬. 준비된 커밋이 여럿이면 생성 순번(seq)이 작은 것부터 (최소 힙) |
| `--sort-by` 동률 | date: `(timestamp, seq)` / author: `(author 소문자, timestamp, seq)` |
| PATH 동률 | goal에서 BFS로 거리표 → start부터 "거리가 1 줄어드는 이웃 중 가장 작은 hash"를 탐욕 선택 |
| 따옴표 없는 여러 단어 | `commit Add login` → 인자 2개이므로 `Invalid args` (명세의 따옴표 규칙을 엄격히 적용) |
| merge | 대상이 현재 커밋의 조상이면 `Already up to date.`, 그 외에는 fast-forward 없이 항상 merge 커밋 생성 |
| 재귀 | 탐색·퀵 정렬 모두 큐/스택 반복 구현 (재귀 한도 회피). 병합 정렬 재귀 깊이는 log n |

## 시간복잡도

V = 커밋 수, E = 부모 간선 수, L = 메시지 토큰 수, k = 결과 수

| 명령 | 자료구조 / 알고리즘 | 시간 |
| --- | --- | --- |
| COMMIT | dict 삽입 + 역색인 갱신 | O(L) |
| BRANCH / SWITCH | dict | O(1) |
| LOG | Kahn 위상 정렬 + 최소 힙 | O((V + E) log V) |
| LOG --sort-by | 병합 정렬 (안정) | 평균·최악 O(V log V) |
| PATH | 무방향 BFS + 탐욕 선택 | O(V + E) |
| ANCESTORS | 부모 방향 BFS + visited | O(V + E) |
| SEARCH | 역색인 조회 | O(1 + k), 여러 단어면 O(Σ 목록 길이) |

## 정렬 알고리즘 비교 (보너스, `bench`)

| 알고리즘 | 평균 | 최악 | 안정 |
| --- | --- | --- | --- |
| 병합 정렬 (사용) | O(n log n) | O(n log n) | O |
| 퀵 정렬 (첫 원소 피벗) | O(n log n) | O(n²) — 정렬된 입력 | 일반적인 제자리 구현은 X |
| 삽입 정렬 | O(n²) | O(n²), 최선 O(n) | O |

측정 예시 (Apple Silicon, Python 3.13, ms):

| 입력 | n | merge | quick | insertion |
| --- | ---: | ---: | ---: | ---: |
| random | 1000 | 2.26 | 1.88 | 25.41 |
| random | 3000 | 7.74 | 6.77 | 240.46 |
| sorted | 1000 | 1.54 | 67.54 | 0.16 |
| sorted | 3000 | 5.10 | 590.21 | 0.47 |

무작위 입력에서는 퀵·병합이 비슷하고 삽입 정렬은 n²로 늘어납니다. 정렬된 입력에서는 퀵 정렬이 최악(n²)으로, 삽입 정렬이 최선(n)으로 바뀝니다. 병합 정렬은 입력과 무관하게 안정적이라 LOG 정렬에 채택했습니다.

## 제약 준수 확인

```bash
grep -rnE "sorted\(|\.sort\(|heapq|networkx" --include='*.py' .   # docstring 2줄(“미사용” 명시) 외 결과 없음
```

## 문서

- `docs/01_GUIDE.md` 수행 가이드
- `docs/02_LEARNING.md` 학습 정리
- `docs/03_EVALUATION.md` 예상 질문
- `docs/04_ANSWERS.md` **평가문항별 답변서 + 시연 순서**
