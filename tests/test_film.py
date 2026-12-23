"""수행 과정 영상(demo/film)이 실제 엔진 동작과 같은 내용을 보여 주는지 확인한다."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = os.path.join(ROOT, "demo", "film")
sys.path.insert(0, FILM)

import build_film  # noqa: E402


class FilmTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_film.build()

    def test_every_checklist_item_passes(self):
        """가이드의 최종 체크리스트 12개가 모두 실제 검사를 통과한다."""
        self.assertEqual(len(self.data["checks"]), 12)
        self.assertEqual([c["label"] for c in self.data["checks"] if not c["ok"]], [])

    def test_sort_stages_end_with_engine_order(self):
        session, _ = build_film.run_session(build_film.AUTHORS)
        commits = list(session.repo.commits.values())
        final = [commits[i].hash for i in self.data["sort"]["stages"][-1][0]]
        self.assertEqual(final, [c.hash for c in session.repo.sorted_log("author")])

    def test_shown_test_count_matches_the_suite(self):
        """화면의 테스트 수가 unittest가 찾는 테스트 수와 같다."""
        suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
        self.assertEqual(sum(row["count"] for row in self.data["tests"]), suite.countTestCases())

    def test_generated_html_is_up_to_date(self):
        """엔진, 테스트, 장면을 고쳤다면 build_film.py를 다시 실행해야 한다."""
        with open(os.path.join(FILM, "index.html"), encoding="utf-8") as fh:
            self.assertTrue(fh.read() == build_film.render(), "python3 demo/film/build_film.py 를 다시 실행하세요")


if __name__ == "__main__":
    unittest.main()
