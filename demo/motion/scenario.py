"""시연 재생기의 장 구성. 명령은 demo/0*.txt에서 읽고, 여기서는 몇 개씩 묶을지만 정한다.

장(chapter) 필드
- id, label, title, desc : 주소(#id), 아래쪽 장 버튼, 제목 화면에 쓰는 글
- size  : 시나리오 파일에서 이 장이 가져갈 명령 수. 합계가 파일의 명령 수와 다르면 빌드가 멈춘다.
- brief : 이 문자열로 시작하는 명령은 앞에서 설명한 과정을 한 단계로 줄여 보여 준다.
- index : True면 커밋할 때 역색인이 바뀌는 단계를 따로 보여 준다.
"""


def chapter(cid, label, title, desc, size, brief=(), index=False):
    return {"id": cid, "label": label, "title": title, "desc": desc,
            "size": size, "brief": tuple(brief), "index": index}


EVALUATION = {"id": "eval", "name": "평가 시연", "files": [
    {"name": "01_basic", "chapters": [
        chapter("e1-1", "1-1 INIT", "저장소 초기화",
                "INIT을 실행하면 main 브랜치, HEAD, 현재 사용자가 어떻게 정해지는지 봅니다.", 2),
        chapter("e1-2", "1-2 BRANCH", "브랜치를 만들고 옮겨 가며 커밋하기",
                "커밋이 현재 브랜치에만 반영되는지, 커밋할 때 브랜치와 역색인이 어떻게 바뀌는지 봅니다.", 7),
        chapter("e1-3", "1-3 LOG", "부모가 먼저 나오는 LOG",
                "커밋 3개로 위상 정렬의 규칙을 익힙니다.", 1),
        chapter("e1-3b", "예시 재현", "미션 결과 예시의 나머지 명령",
                "PATH, SEARCH, 작성자 정렬을 짧게 실행합니다. 자세한 과정은 뒤의 1-4와 1-6에서 봅니다.", 3,
                brief=("path", "log")),
    ]},
    {"name": "02_graph", "chapters": [
        chapter("e1-4s", "이력 준비", "갈라졌다가 합쳐지는 이력 만들기",
                "PATH와 ANCESTORS에 쓸 커밋 6개를 만듭니다. merge 커밋은 부모가 2개입니다.", 10, brief=("commit",)),
        chapter("e1-3m", "1-3 merge LOG", "merge가 있을 때의 LOG",
                "부모가 2개인 커밋은 두 부모가 모두 나온 뒤에 출력되는지 봅니다.", 1),
        chapter("e1-4", "1-4 PATH", "두 커밋 사이의 최단 경로",
                "목표 커밋에서 BFS로 거리를 구한 다음, 거리가 줄어드는 쪽으로 걸어갑니다.", 3,
                brief=("path 806ef5d", "path 05123e5")),
        chapter("e1-5", "1-5 ANCESTORS", "빠짐없이, 중복 없이 조상 찾기",
                "부모 방향으로만 BFS를 돌려 도달하는 커밋을 모읍니다.", 2),
        chapter("e1-4n", "1-4 No path", "이어지지 않은 두 커밋",
                "첫 커밋 전에 브랜치를 만들면 시작점이 2개가 됩니다. 이때 PATH는 No path를 출력합니다.", 6,
                brief=("commit",)),
    ]},
    {"name": "03_search_sort", "chapters": [
        chapter("e1-6a", "역색인 만들기", "커밋할 때마다 쌓이는 역색인",
                "작성자를 바꿔 가며 커밋 5개를 만들고, 키워드와 작성자 색인이 채워지는 과정을 봅니다.", 10,
                brief=("commit",), index=True),
        chapter("e1-6b", "1-6 SEARCH", "역색인으로 검색하기",
                "커밋을 하나씩 훑지 않고 색인에서 바로 찾습니다. 여러 단어와 작성자 검색도 봅니다.", 6),
        chapter("e1-6c", "1-6 정렬", "병합 정렬로 LOG 정렬하기",
                "날짜순과 작성자순으로 정렬합니다. 반으로 나눈 목록을 다시 합치는 과정을 봅니다.", 2),
    ]},
]}

ERRORS = {"id": "errors", "name": "에러 메시지", "files": [
    {"name": "04_errors", "chapters": [
        chapter("x1", "초기화 전", "INIT 전후에 달라지는 결과",
                "저장소가 없을 때와 커밋이 없을 때의 메시지를 봅니다.", 4),
        chapter("x2", "커밋 인자", "커밋 메시지를 잘못 쓴 경우",
                "따옴표가 닫히지 않았거나 빠졌을 때 어떤 메시지가 나오는지 봅니다.", 2),
        chapter("x3", "없는 대상", "브랜치나 커밋을 찾을 수 없는 경우",
                "없는 이름, 이미 있는 이름, 없는 hash를 넣어 봅니다.", 4),
        chapter("x4", "옵션과 명령", "옵션 값이나 명령 이름이 틀린 경우",
                "지원하지 않는 옵션과 명령을 넣고, 마지막으로 도움말을 봅니다.", 4),
    ]},
]}

BONUS = {"id": "bonus", "name": "보너스", "files": [
    {"name": "05_bonus", "chapters": [
        chapter("b1", "MERGE", "부모가 2개인 merge 커밋",
                "갈라진 두 브랜치를 합치고, 이미 합친 브랜치를 다시 합치면 어떻게 되는지 봅니다.", 9, brief=("commit",)),
        chapter("b1b", "동률 PATH", "최단 경로가 2개일 때",
                "길이가 같은 경로가 여러 개면 사전순으로 가장 작은 경로를 고릅니다.", 3, brief=("log", "ancestors")),
        chapter("b2", "DIFF", "두 파일을 줄 단위로 비교하기",
                "공통으로 남는 줄을 가장 길게 찾는 LCS로 삭제와 추가를 구분합니다.", 1),
        chapter("b3", "정렬 비교", "정렬 알고리즘 3종의 실행 시간",
                "입력이 무작위일 때와 이미 정렬돼 있을 때 순위가 어떻게 바뀌는지 봅니다.", 1),
    ]},
]}

PROGRAMS = [EVALUATION, ERRORS, BONUS]

# bench는 실행할 때마다 값이 달라지므로 한 번 측정한 결과를 적어 두고 쓴다.
# 2026-12-23, Apple Silicon, Python 3.13에서 run_benchmark()를 실행한 값. (입력, n, 알고리즘, ms)
BENCH_ROWS = [
    ("random", 100, "merge", 0.37), ("random", 100, "quick", 0.12), ("random", 100, "insertion", 0.28),
    ("sorted", 100, "merge", 0.13), ("sorted", 100, "quick", 0.75), ("sorted", 100, "insertion", 0.01),
    ("random", 1000, "merge", 2.29), ("random", 1000, "quick", 1.86), ("random", 1000, "insertion", 25.95),
    ("sorted", 1000, "merge", 1.57), ("sorted", 1000, "quick", 66.88), ("sorted", 1000, "insertion", 0.16),
    ("random", 3000, "merge", 7.54), ("random", 3000, "quick", 6.74), ("random", 3000, "insertion", 239.80),
    ("sorted", 3000, "merge", 5.07), ("sorted", 3000, "quick", 591.11), ("sorted", 3000, "insertion", 0.48),
]
