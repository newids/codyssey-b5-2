"""수행 과정 영상(demo/video)이 실제 엔진 동작과 같은 내용을 보여 주는지 확인한다."""

from __future__ import annotations

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = os.path.join(ROOT, "demo", "video")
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

    def test_hub_shows_the_modules_commands_really_imports(self):
        """허브 장면에 연결되는 모듈이 commands.py가 실제로 불러오는 모듈과 같다."""
        with open(os.path.join(ROOT, "mini_git", "commands.py"), encoding="utf-8") as fh:
            imported = re.findall(r"^from mini_git\.(\w+) import", fh.read(), re.M)
        self.assertEqual([row["file"] for row in self.data["hub"]], [f"{name}.py" for name in imported])

    def test_filmstrip_cards_quote_real_source(self):
        """필름스트립 카드의 코드가 저장소의 소스에 연속해서 그대로 있다."""
        for card in self.data["evidence"]:
            with open(os.path.join(ROOT, "mini_git", card["file"]), encoding="utf-8") as fh:
                source = [line.strip() for line in fh]
            lines = [line.strip() for line in card["code"]]
            self.assertTrue(lines)
            self.assertTrue(any(source[i:i + len(lines)] == lines for i in range(len(source))), card["file"])

    def test_shown_test_count_matches_the_suite(self):
        """화면의 테스트 수가 unittest가 찾는 테스트 수와 같다."""
        suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
        self.assertEqual(sum(row["count"] for row in self.data["tests"]), suite.countTestCases())

    def test_narration_follows_the_scene_order(self):
        """원고의 장면 이름이 player.js에 있고, 문장이 재생 순서대로 놓여 있다."""
        with open(os.path.join(FILM, "player.js"), encoding="utf-8") as fh:
            scenes = re.findall(r"^  \{name:'([^']+)'", fh.read(), re.M)
        with open(os.path.join(FILM, "narration.json"), encoding="utf-8") as fh:
            lines = json.load(fh)
        self.assertEqual({line["scene"] for line in lines}, set(scenes))
        order = [(scenes.index(line["scene"]), line["at"]) for line in lines]
        self.assertEqual(order, sorted(set(order)))

    def test_every_scene_has_sound_cues(self):
        with open(os.path.join(FILM, "player.js"), encoding="utf-8") as fh:
            scenes = re.findall(r"^  \{name:'([^']+)'", fh.read(), re.M)
        with open(os.path.join(FILM, "cues.js"), encoding="utf-8") as fh:
            cues = re.findall(r"^  '([^']+)'[:(]", fh.read(), re.M)
        self.assertEqual(cues, scenes)

    def test_page_links_to_the_demo_player_and_the_repository(self):
        with open(os.path.join(FILM, "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn('href="https://newids.github.io/codyssey-b5-2/"', html)
        self.assertIn('href="https://github.com/newids/codyssey-b5-2" aria-label="GitHub 저장소"', html)

    def test_generated_html_is_up_to_date(self):
        """엔진, 테스트, 장면을 고쳤다면 build_film.py를 다시 실행해야 한다."""
        with open(os.path.join(FILM, "index.html"), encoding="utf-8") as fh:
            self.assertTrue(fh.read() == build_film.render(), "python3 demo/video/build_film.py 를 다시 실행하세요")


if __name__ == "__main__":
    unittest.main()
