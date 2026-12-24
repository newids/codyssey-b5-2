"""시연 재생기(demo/player)가 실제 엔진 동작과 같은 내용을 보여 주는지 확인한다."""

from __future__ import annotations

import os
import sys
import unittest

from mini_git import graph, repository, sorting
from mini_git.commands import Session, execute

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTION = os.path.join(ROOT, "demo", "player")
sys.path.insert(0, MOTION)

import build_motion  # noqa: E402
import scenario  # noqa: E402


class MotionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.originals = (graph.MinHeap, graph.deque, graph.bfs_distances, repository.merge_sort, sorting._merge)
        cls.programs = build_motion.build()

    def commands(self):
        for program in self.programs:
            for chapter in program["chapters"]:
                for command in chapter["cmds"]:
                    yield chapter, command

    def steps(self, chapter_id, line):
        return next(m["steps"] for c, m in self.commands() if c["id"] == chapter_id and m["line"] == line)

    def test_outputs_match_plain_engine(self):
        """기록용 엔진의 출력이 원래 엔진의 출력과 모두 같다(측정값인 bench만 제외)."""
        cwd = os.getcwd()
        os.chdir(ROOT)
        self.addCleanup(os.chdir, cwd)
        for program in self.programs:
            for chapter in program["chapters"]:
                if chapter["first"]:  # 시나리오 파일마다 새 세션에서 시작한다
                    session = Session(clock=build_motion.demo_clock())
                for command in chapter["cmds"]:
                    if command["line"] != "bench":
                        self.assertEqual(command["out"], execute(session, command["line"]), command["line"])

    def test_every_demo_command_is_played_in_order(self):
        """demo/0*.txt의 명령이 빠지거나 순서가 바뀌지 않는다(종료 명령 quit만 제외)."""
        expected = []
        for name in ("01_basic", "02_graph", "03_search_sort", "04_errors", "05_bonus"):
            with open(os.path.join(ROOT, "demo", name + ".txt"), encoding="utf-8") as fh:
                lines = [line.strip() for line in fh]
            expected += [x for x in lines if x and not x.startswith("#") and x != "quit"]
        self.assertEqual([command["line"] for _, command in self.commands()], expected)

    def test_chapter_sizes_must_cover_the_demo_file(self):
        """시나리오 파일에 명령을 더하고 장 구성을 고치지 않으면 빌드가 멈춘다."""
        broken = [dict(scenario.PROGRAMS[0]["files"][0], chapters=scenario.PROGRAMS[0]["files"][0]["chapters"][:1])]
        with self.assertRaises(ValueError):
            build_motion.trace_program({"files": broken})

    def test_every_step_has_explanation_and_visible_focus(self):
        """모든 단계에 쉬운 설명과 주목할 곳이 있고, 그 영역이 화면에 있다."""
        for _, command in self.commands():
            self.assertTrue(command["steps"], command["line"])
            for step in command["steps"]:
                self.assertTrue(step["why"], step["cap"])
                self.assertIn(len(step["at"]), (1, 2), step["cap"])
                areas = {"cmd"} | {pane["at"] for pane in step["s"]["panes"]}
                if step["s"]["scene"] not in ("diff", "bench"):
                    areas.add("graph")
                for area, tag in step["at"]:
                    self.assertIn(area, areas, step["cap"])
                    self.assertTrue(tag)

    def test_log_steps_pop_parents_before_children(self):
        steps = self.steps("e1-3m", "log")
        popped = [step["k"] for step in steps if step["op"] == "pop"]
        parents = {c["h"]: c["p"] for c in steps[-1]["s"]["commits"]}
        self.assertEqual(len(popped), 6)
        for index, commit_hash in enumerate(popped):
            self.assertTrue(set(parents[commit_hash]) <= set(popped[:index]))

    def test_path_steps_walk_the_printed_path(self):
        for chapter, line in (("e1-4", "path da1122f a2b633d"), ("b1b", "path 05123e5 6b5b581")):
            walked = [step["k"] for step in self.steps(chapter, line) if step["op"] == "walk"]
            out = next(m["out"] for _, m in self.commands() if m["line"] == line)
            self.assertEqual("Path: " + " -> ".join([line.split()[1]] + walked), out)

    def test_error_outputs_are_marked_as_errors(self):
        for _, command in self.commands():
            is_error = command["steps"][-1]["op"] == "error"
            looks_wrong = command["out"].startswith(("Invalid", "Unknown", "Not init", "Branch already"))
            self.assertEqual(is_error, looks_wrong, command["line"])

    def test_tracing_restores_the_engine(self):
        """기록이 끝나면 엔진 모듈이 원래 함수로 돌아온다."""
        self.assertEqual(self.originals, (
            graph.MinHeap, graph.deque, graph.bfs_distances, repository.merge_sort, sorting._merge))

    def test_page_links_to_the_film_and_the_repository(self):
        with open(os.path.join(MOTION, "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn('href="https://newids.github.io/codyssey-b5-2/video/"', html)
        self.assertIn('href="https://github.com/newids/codyssey-b5-2" aria-label="GitHub 저장소"', html)

    def test_generated_html_is_up_to_date(self):
        """엔진, 시나리오, 템플릿을 고쳤다면 build_motion.py를 다시 실행해야 한다."""
        with open(os.path.join(MOTION, "index.html"), encoding="utf-8") as fh:
            self.assertTrue(fh.read() == build_motion.render(), "python3 demo/player/build_motion.py 를 다시 실행하세요")


if __name__ == "__main__":
    unittest.main()
