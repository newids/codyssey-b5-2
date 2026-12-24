"""기록한 사건을 화면 단계와 쉬운 설명으로 바꾼다.

단계마다 cap(지금 일어나는 일), why(그 이유), at(주목할 영역과 이름표 1~2개)을 채운다.
숫자와 hash는 모두 엔진이 실행한 결과에서 가져온다.
"""

from __future__ import annotations

from mini_git import graph
from mini_git.diff import lcs_table
from mini_git.inverted_index import tokenize

import panes

REPEAT_MS = 2600  # 같은 과정이 되풀이될 때 한 단계에 머무는 시간


def names(hashes) -> str:
    return ", ".join(hashes)


# ---------------------------------------------------------------------------
# COMMIT / MERGE
# ---------------------------------------------------------------------------
def commit_node(t, commit, before) -> None:
    """hash 생성과 노드 연결. 이 시점에 브랜치 이름표는 아직 옮기기 전 위치로 그린다."""
    shown = [panes.refs(), panes.index("kw", t.repo), panes.index("au", t.repo)]
    t.step("hash", "이 커밋을 구분할 hash를 만듭니다. {}.".format(commit.hash),
           "순번, 작성자, 메시지를 이은 '{}|{}|{}'의 SHA-1 앞 7자리입니다. 순번이 매번 달라 같은 메시지도 다른 hash가 되고, 그래도 겹치면 자릿수를 늘립니다.".format(
               commit.seq, commit.author, commit.message),
           "commit.make_hash", [("cmd", commit.hash)], commit.hash, shown=shown, branches=before, hidden=commit.hash)
    if commit.parents:
        cap = "새 커밋을 부모 {} 커밋에 연결합니다.".format(commit.parents[0])
        why = "HEAD가 가리키던 커밋이 부모가 됩니다. 화살표는 자식에서 부모로 향하고, 커밋은 부모만 기억합니다."
    else:
        cap = "부모가 없는 첫 커밋을 저장소에 넣습니다."
        why = "main이 아직 아무 커밋도 가리키지 않아 부모가 없습니다. 이런 커밋을 루트라고 합니다."
    t.step("node", cap, why, "Repository._add_commit", [("graph", "새 커밋")], commit.hash, shown=shown,
           branches=before, hot={commit.hash: "on"}, edges=[(commit.hash, p) for p in commit.parents])
    others = [name for name in t.repo.branches if name != commit.branch]
    why = "HEAD는 브랜치 이름을 가리키므로 따로 바꿀 필요가 없습니다."
    if others:
        why += " 현재 브랜치만 움직이고 {} 브랜치는 그대로입니다.".format(names(others))
    t.step("move", "{} 브랜치가 새 커밋을 가리킵니다.".format(commit.branch), why, "Repository._add_commit",
           [("graph", "{} 이동".format(commit.branch)), ("refs", "가리키는 커밋 변경")], commit.hash,
           shown=shown, hot={commit.hash: "on"})


def commit_index(t, commit) -> None:
    terms = tokenize(commit.message)
    shown = [panes.index("kw", t.repo, terms), panes.index("au", t.repo, [commit.author.lower()])]
    if not t.index:
        shown = [panes.refs()] + shown
    t.step("index", "메시지의 단어 {}개와 작성자를 역색인에 넣습니다.".format(len(terms)),
           "메시지를 공백으로 나누고 소문자로 바꿔 단어마다 이 커밋을 적어 둡니다. 커밋할 때 미리 적어 두면 검색할 때 커밋을 훑지 않아도 됩니다.",
           "Repository._index", [("kw", "단어마다 추가"), ("au", "작성자 추가")], commit.hash,
           shown=shown, hot={commit.hash: "on"})


def commit_brief(t, commit) -> None:
    hot, edges = {commit.hash: "on"}, [(commit.hash, p) for p in commit.parents]
    if len(commit.parents) > 1:
        t.step("commit", "부모가 2개인 merge 커밋을 만듭니다.",
               "첫째 부모는 현재 브랜치의 {}, 둘째 부모는 합칠 브랜치의 {}입니다. 부모가 2개라서 이력은 트리가 아니라 DAG가 됩니다.".format(*commit.parents),
               "Repository.merge", [("graph", "부모 2개"), ("refs", "{}만 이동".format(commit.branch))], commit.hash,
               shown=[panes.refs()], hot=hot, edges=edges)
        return
    where = "부모는 {}입니다.".format(commit.parents[0]) if commit.parents else "부모가 없는 루트입니다."
    shown = [panes.index("kw", t.repo), panes.index("au", t.repo)] if t.index else [panes.refs()]
    second = [] if t.index else [("refs", "{} 이동".format(commit.branch))]
    t.step("commit", "{} 브랜치에 {} 커밋을 추가합니다.".format(commit.branch, commit.hash),
           "{} 작성자는 {}이고, {} 브랜치가 새 커밋을 가리킵니다.".format(where, commit.author, commit.branch),
           "Repository.commit", [("graph", "새 커밋")] + second, commit.hash, ms=REPEAT_MS,
           shown=shown, hot=hot, edges=edges)


def merge_check(t, ours, theirs) -> None:
    """is_ancestor의 BFS 결과를 한 단계로 보여 준다."""
    reached = t.dist
    is_merged = theirs in reached
    hot = {**{h: "seen" for h in reached}, theirs: "on"}
    t.step("check", "합칠 커밋이 이미 포함돼 있는지 확인합니다. {}.".format("포함돼 있습니다" if is_merged else "아직 없습니다"),
           "현재 커밋 {}에서 부모 방향으로 BFS를 돌려 도달한 커밋을 옅게 칠했습니다. 합칠 {} 커밋이 {}.".format(
               ours, theirs, "그 안에 있으므로 새로 합칠 내용이 없습니다" if is_merged else "그 안에 없으므로 merge 커밋이 필요합니다"),
           "graph.is_ancestor", [("graph", "현재 커밋의 조상 확인")], theirs, shown=[panes.refs()], hot=hot)


# ---------------------------------------------------------------------------
# LOG
# ---------------------------------------------------------------------------
def log_steps(t) -> None:
    commits, order = t.repo.commits, []
    badge_name = "숫자: 아직 출력하지 않은 부모 수"
    for event in t.heap_events:
        current = event["pop"]
        if current is not None:
            order = order + [current]
        left = {h: len([p for p in c.parents if p not in order]) for h, c in commits.items() if h not in order}
        shown = [
            panes.chips("heap", "준비 목록 (최소 힙)", [(h, "순번 {}".format(commits[h].seq)) for h in event["heap"]],
                        "순번이 작은 것부터"),
            panes.chips("order", "출력 순서", [(h, "") for h in order], hot=[current], empty="아직 없음", w=1.6)]
        common = {"shown": shown, "badge": {"name": badge_name, "v": left}}
        if current is None:
            t.step("ready", "커밋마다 부모 수를 세고, 0인 커밋을 준비 목록에 넣습니다.",
                   "부모가 없으면 먼저 나와야 할 커밋이 없으므로 바로 출력할 수 있습니다. 이 방법이 위상 정렬의 Kahn 알고리즘입니다.",
                   "graph.topological_order", [("graph", "남은 부모 수"), ("heap", "부모 수 0")],
                   hot={h: "on" for h in event["push"]}, **common)
            continue
        log_pop(t, current, order, event, left, common)


def log_pop(t, current, order, event, left, common) -> None:
    commits = t.repo.commits
    children = [h for h, c in commits.items() if current in c.parents]
    ready = [h for h in commits if h in event["push"]]
    waiting = [h for h in children if h not in ready]
    if not children:
        why = "이 커밋을 부모로 둔 커밋이 없습니다. 준비 목록에 남은 커밋을 이어서 꺼냅니다." if event["heap"] else \
            "준비 목록이 비었고 커밋 {}개가 모두 나왔습니다. 하나라도 남았다면 사이클이 있다는 뜻입니다.".format(len(order))
    else:
        why = "자식의 남은 부모 수를 1씩 줄입니다."
        if ready:
            why += " 0이 된 {} 커밋은 준비 목록에 들어갑니다.".format(names(ready))
        if waiting:
            why += " {} 커밋은 다른 부모가 아직 {}개 남아 기다립니다.".format(names(waiting), left[waiting[0]])
    t.step("pop", "{} 커밋을 꺼내 {}번째로 출력합니다.".format(current, len(order)), why, "MinHeap.pop",
           [("order", "{}번째".format(len(order))), ("graph", "자식의 숫자 감소" if children else "자식 없음")], current,
           ms=REPEAT_MS + 600, hot={**{h: "seen" for h in order}, current: "on"},
           edges=[(h, current) for h in children], **common)


def sort_steps(t, sort_by, source) -> None:
    def label(commit):
        return commit.author if sort_by == "author" else commit.short_time()[11:16]

    def items(commits):
        return [(c.hash, label(c)) for c in commits]

    rule = "작성자 이름, 시각, 순번" if sort_by == "author" else "시각, 순번"
    t.step("split", "커밋 {}개를 한 개씩 남을 때까지 반으로 나눕니다.".format(len(source)),
           "한 개짜리 목록은 이미 정렬된 목록입니다. 이제 둘씩 합치면서 정렬합니다. 비교 기준은 {} 순서입니다.".format(rule),
           "sorting.merge_sort", [("input", "정렬 전 순서")], shown=[panes.chips("input", "정렬 전", items(source))])
    for left, right, merged in t.merges:
        shown = [panes.chips("left", "왼쪽 목록", items(left)), panes.chips("right", "오른쪽 목록", items(right)),
                 panes.chips("merged", "합친 결과", items(merged), hot=[c.hash for c in merged], group="m", w=1.8)]
        t.step("merge", "{}개와 {}개를 합쳐 {}개짜리 정렬된 목록을 만듭니다.".format(len(left), len(right), len(merged)),
               "두 목록의 맨 앞끼리 비교해 작은 쪽을 먼저 가져옵니다. 기준이 같으면 왼쪽을 먼저 가져와 원래 순서를 지킵니다. 이것이 안정 정렬입니다.",
               "sorting._merge", [("merged", "작은 쪽부터"), ("graph", "합치는 커밋")], ms=REPEAT_MS + 600,
               shown=shown, hot={c.hash: "on" for c in merged})


# ---------------------------------------------------------------------------
# PATH / ANCESTORS
# ---------------------------------------------------------------------------
def bfs_steps(t, source, mode) -> None:
    is_path = mode == "path"
    badge_name = "숫자: {} {}까지 거리".format("목표" if is_path else "시작", source)
    direction = "부모와 자식" if is_path else "부모"
    linked = graph.undirected_neighbors(t.repo.commits) if is_path else graph.parent_neighbors(t.repo.commits)
    seen: list[str] = []
    for event in t.bfs_events:
        current, new = event["cur"], event["new"]
        seen = seen + new
        dist = {h: t.dist[h] for h in seen}
        shown = [panes.chips("queue", "BFS 큐", [(h, "거리 {}".format(t.dist[h])) for h in event["queue"]], "앞에서 꺼내고 뒤에 넣기"),
                 panes.chips("found", "발견한 커밋", [(h, "거리 {}".format(d)) for h, d in dist.items()], hot=new, group="f", w=1.6)]
        common = {"shown": shown, "badge": {"name": badge_name, "v": dist}}
        if current is None:
            why = "목표에서 시작해 모든 커밋까지의 거리를 먼저 구합니다. 간선을 양방향으로 보아 형제 브랜치끼리도 이어집니다." if is_path else \
                "이번에는 부모 방향으로만 따라갑니다. 그래서 도달한 커밋이 모두 조상입니다."
            t.step("start", "{} 커밋을 거리 0으로 두고 큐에 넣습니다.".format(source), why, "graph.bfs_distances",
                   [("graph", "목표에서 출발" if is_path else "여기서 출발"), ("queue", "첫 커밋")], source, hot={source: "on"}, **common)
            continue
        if new:
            cap = "{}의 이웃에서 {} 커밋을 새로 발견합니다.".format(current, names(new))
            why = "{} 방향으로 이어진 커밋 중 처음 보는 것만 거리({})를 적고 큐에 넣습니다. 가까운 것부터 보므로 처음 적은 거리가 최단입니다.".format(
                direction, t.dist[new[0]])
        elif not linked(current):
            cap = "{} 커밋에는 따라갈 {} 없습니다.".format(current, "간선이" if is_path else "부모가")
            why = "부모도 자식도 없는 커밋이라 BFS가 여기서 끝납니다." if is_path else "부모가 없는 루트 커밋입니다. 이 방향의 탐색은 여기서 끝납니다."
        else:
            cap = "{}의 이웃에는 새로 발견할 커밋이 없습니다.".format(current)
            why = "이미 거리를 적은 커밋은 다시 넣지 않습니다. 그래서 갈라졌다 합쳐진 이력에서도 같은 커밋이 두 번 나오지 않습니다."
        t.step("visit", cap, why, "graph.bfs_distances",
               [("graph", "이웃 확인"), ("queue", "{}개 대기".format(len(event["queue"])))], current, ms=REPEAT_MS,
               hot={**{h: "seen" for h in seen}, current: "on"}, edges=[(current, h) for h in new], **common)


def path_steps(t, start, goal, route) -> None:
    if not t.brief:
        bfs_steps(t, goal, "path")
    commits, dist = t.repo.commits, t.dist
    badge = {"name": "숫자: 목표 {}까지 거리".format(goal), "v": dist}
    if t.brief:
        t.step("start", "목표 {}에서 BFS로 모든 커밋까지의 거리를 구합니다.".format(goal),
               "큐로 거리를 구하는 자세한 과정은 1-4의 첫 PATH에서 보여 주고, 여기서는 결과만 표시합니다." if goal != start else "출발과 목표가 같아 출발점의 거리가 0입니다.",
               "graph.bfs_distances", [("graph", "목표까지 거리")], goal, hot={**{h: "seen" for h in dist}, goal: "on"}, badge=badge)
    if route is None:
        return
    neighbors = graph.undirected_neighbors(commits)
    for i, nxt in enumerate(route[1:], start=1):
        current, walked = route[i - 1], route[:i + 1]
        near = [h for h in neighbors(current) if dist.get(h) == dist[current] - 1]
        why = "거리가 {}에서 {}{} 줄어드는 이웃만 따라가면 돌아가는 일 없이 목표에 닿습니다.".format(
            dist[current], dist[nxt], "으로" if dist[nxt] in (0, 3, 6) else "로")
        if len(near) > 1:
            why = "거리가 줄어드는 이웃은 {}입니다. 어느 쪽으로 가도 길이가 같으므로 hash가 사전순으로 가장 작은 {} 커밋을 고릅니다.".format(
                names(near), nxt)
        t.step("walk", "{}에서 {} 커밋으로 한 칸 갑니다.".format(current, nxt), why, "graph._walk_lexicographic",
               [("graph", "거리 {} → {}".format(dist[current], dist[nxt])), ("route", "경로에 추가")], nxt, badge=badge,
               shown=[panes.chips("near", "거리가 줄어드는 이웃", [(h, "거리 {}".format(dist[h])) for h in near], hot=[nxt], group="n"),
                      panes.chips("route", "지금까지의 경로", [(h, "") for h in walked], hot=[nxt], w=1.6)],
               hot={**{h: "seen" for h in walked}, nxt: "on"}, edges=list(zip(walked, walked[1:])))


# ---------------------------------------------------------------------------
# SEARCH
# ---------------------------------------------------------------------------
def search_steps(t, at, terms, query, result) -> None:
    index = t.repo.keyword_index if at == "kw" else t.repo.author_index
    counts = [len(index.lookup(term)) for term in terms]
    listed = "커밋 {}개".format(counts[0]) if len(terms) == 1 else names("{} {}개".format(term, n) for term, n in zip(terms, counts))
    hot = {h: "seen" for term in terms for h in index.lookup(term)}
    cap = "색인에서 {} 항목을 찾습니다. {}.".format(names(terms), listed if any(counts) else "없습니다")
    why = "단어를 키로 쓰는 해시맵이라 커밋이 아무리 많아도 한 번에 찾습니다."
    if query != query.lower():
        why = "입력한 {} 대신 소문자 {} 항목을 찾습니다. 색인도 소문자로 적어 두어 대소문자와 상관없이 같은 결과가 나옵니다.".format(
            query, query.lower())
    t.step("lookup", cap, why, "InvertedIndex.lookup",
           [(at, "항목 조회" if any(counts) else "항목 없음")], shown=[panes.index("kw", t.repo, terms if at == "kw" else ()),
                                                              panes.index("au", t.repo, terms if at == "au" else ())], hot=hot)
    if len(terms) > 1:
        both = [c.hash for c in result]
        lists = [panes.chips("term{}".format(i), term, [(h, "") for h in index.lookup(term)], hot=both, group="t{}".format(i))
                 for i, term in enumerate(terms)]
        t.step("and", "모든 목록에 들어 있는 커밋만 남깁니다.",
               "여러 단어로 검색하면 단어를 전부 포함한 커밋만 결과가 됩니다. 두 목록의 교집합을 구하면 됩니다.",
               "inverted_index.intersect", [("term0", terms[0]), ("term1", terms[1])], shown=lists, hot={h: "on" for h in both})


# ---------------------------------------------------------------------------
# DIFF / BENCH
# ---------------------------------------------------------------------------
def diff_steps(t, old, new, result) -> None:
    """엔진이 낸 결과의 접두사(공통, 삭제, 추가)를 따라가며 LCS 표에서 지나온 칸을 복원한다."""
    table, cells, i, j = lcs_table(old, new), [(0, 0)], 0, 0

    def shown(done):
        return [panes.lines("old", "이전 파일", [(" ", x, "on" if n == i else "") for n, x in enumerate(old)], w=0.8),
                panes.lines("new", "새 파일", [(" ", x, "on" if n == j else "") for n, x in enumerate(new)], w=0.8),
                panes.grid(table, old, new, cells),
                panes.lines("result", "비교 결과", [(x[0], x[2:], {"-": "del", "+": "add"}.get(x[0], "")) for x in result[:done]])]

    t.step("lcs", "두 파일에서 공통으로 남길 수 있는 줄의 최대 개수를 표로 구합니다.",
           "칸마다 그 위치 뒤에 남은 줄끼리의 최장 공통 길이를 적습니다. 왼쪽 위의 숫자({})가 두 파일 전체의 공통 줄 수입니다.".format(table[0][0]),
           "diff.lcs_table", [("lcs", "공통 줄 {}개".format(table[0][0]))], scene="diff", shown=shown(0))
    for n, line in enumerate(result, start=1):
        text = line[2:]
        if line[0] == " ":
            cap, why = "두 파일의 '{}' 줄이 같아 그대로 둡니다.".format(text), "같은 줄이면 양쪽 모두 다음 줄로 넘어갑니다. 표에서는 대각선으로 움직입니다."
            i, j, tag = i + 1, j + 1, "공통"
        elif line[0] == "-":
            cap, why = "이전 파일의 '{}' 줄을 삭제로 표시합니다.".format(text), "이 줄을 빼도 남은 공통 줄 수가 줄지 않습니다. 표에서는 아래로 움직입니다."
            i, tag = i + 1, "삭제"
        else:
            cap, why = "새 파일의 '{}' 줄을 추가로 표시합니다.".format(text), "이전 파일에서 짝을 찾을 수 없는 줄입니다. 표에서는 오른쪽으로 움직입니다."
            j, tag = j + 1, "추가"
        cells = cells + [(i, j)]
        t.step("line", cap, why, "diff.diff_lines", [("result", tag), ("lcs", "표에서 이동")], text, ms=REPEAT_MS,
               scene="diff", shown=shown(n))


def bench_steps(t, rows) -> None:
    size = max(n for _, n, _, _ in rows)
    ms = {(kind, name): value for kind, n, name, value in rows if n == size}
    shown = [panes.bars(kind, title, [(n, name, value) for k, n, name, value in rows if k == kind and n >= 1000])
             for kind, title in (("random", "무작위 입력"), ("sorted", "이미 정렬된 입력"))]
    recorded = " 화면의 값은 미리 측정해 둔 결과라서 직접 실행하면 조금 다릅니다."
    t.step("measure", "무작위 {}개에서는 삽입 정렬만 {:.0f}ms로 느립니다.".format(size, ms["random", "insertion"]),
           "병합과 퀵 정렬은 n log n, 삽입 정렬은 n²에 비례합니다. 개수가 3배가 되면 삽입 정렬은 약 9배 느려집니다." + recorded,
           "benchmark.run_benchmark", [("random", "삽입 정렬이 느림")], scene="bench", shown=shown)
    t.step("measure", "이미 정렬된 {}개에서는 퀵 정렬이 {:.0f}ms로 가장 느립니다.".format(size, ms["sorted", "quick"]),
           "첫 원소를 기준으로 나누는데 그 값이 늘 가장 작아 한쪽으로만 몰립니다. 반대로 삽입 정렬은 옮길 것이 없어 가장 빠릅니다.",
           "sorting.quick_sort", [("sorted", "퀵 정렬의 최악")], scene="bench", shown=shown)
    t.step("out", "LOG 정렬에는 병합 정렬을 씁니다.",
           "두 입력에서 {:.0f}ms와 {:.0f}ms로 비슷합니다. 입력에 상관없이 n log n이고 안정 정렬이라 순서가 뒤바뀌지 않습니다.".format(
               ms["random", "merge"], ms["sorted", "merge"]),
           "sorting.merge_sort", [("random", "병합 {}ms".format(ms["random", "merge"])), ("sorted", "병합 {}ms".format(ms["sorted", "merge"]))],
           scene="bench", shown=shown, show=True)
