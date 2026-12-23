"""그래프 아래에 놓는 보조 화면(pane)을 만든다. type에 따라 template.html이 그리는 방법이 정해진다.

- refs  : HEAD → 브랜치 → 커밋 (내용은 상태의 br, head에서 가져온다)
- chips : 순서가 있는 hash 목록 [hash, 덧붙일 글, 강조]
- rows  : 단어 → hash 목록 (역색인)
- lines : 파일 내용이나 diff 결과 [기호, 글, 강조]
- grid  : LCS 표
- bars  : 실행 시간 막대
"""

from __future__ import annotations


def refs() -> dict:
    return {"at": "refs", "type": "refs", "title": "HEAD와 브랜치", "w": 2}


def chips(at, title, items, note="", empty="비어 있음", hot=(), group="z", w=1) -> dict:
    """items: (hash, 덧붙일 글) 목록. group이 같으면 화면 사이를 이동하는 같은 칩으로 다룬다."""
    return {"at": at, "type": "chips", "title": title, "note": note, "empty": empty, "g": group, "w": w,
            "items": [[h, sub, h in hot] for h, sub in items]}


def index(at, repo, terms=()) -> dict:
    """terms는 지금 주목할 단어들."""
    is_keyword = at == "kw"
    postings = (repo.keyword_index if is_keyword else repo.author_index)._postings
    return {"at": at, "type": "rows", "title": "키워드 색인" if is_keyword else "작성자 색인",
            "note": "단어 → 커밋", "w": 2.4 if is_keyword else 1,
            "rows": [[term, list(hashes), term in terms] for term, hashes in postings.items()]}


def lines(at, title, rows, w=1) -> dict:
    return {"at": at, "type": "lines", "title": title, "w": w, "rows": [list(row) for row in rows]}


def grid(table, old, new, path) -> dict:
    return {"at": "lcs", "type": "grid", "title": "LCS 표", "note": "남은 줄끼리의 최장 공통 길이", "w": 2.4,
            "table": [list(row) for row in table], "old": list(old), "new": list(new), "path": [list(p) for p in path]}


def bars(at, title, rows) -> dict:
    """rows: (n, 알고리즘, ms) 목록."""
    return {"at": at, "type": "bars", "title": title, "w": 1, "rows": [list(row) for row in rows]}
