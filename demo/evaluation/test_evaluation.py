"""평가 답변 영상이 평가문항 원본, 실제 엔진, 대본과 어긋나지 않는지 확인한다.

    python3 -m unittest discover -s demo/evaluation

tests/에 두면 가이드 영상에 나오는 테스트 수가 바뀌므로 영상 옆에 둔다.
"""

from __future__ import annotations

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import answers  # noqa: E402
import build_evaluation  # noqa: E402


class EvaluationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_evaluation.build()
        cls.asked = [scene for scene in cls.data["scenes"] if scene["question"]]

    def test_every_source_question_is_answered_word_for_word(self):
        """원본의 글머리표 20개가 순서와 문장 그대로 장면이 된다."""
        with open(answers.SOURCE, encoding="utf-8") as fh:
            source = [line[2:].strip().replace("&lt;", "<").replace("&gt;", ">") for line in fh if line.startswith("- ")]
        self.assertEqual(len(source), 20)
        self.assertEqual([scene["question"] for scene in self.asked], source)
        self.assertEqual([scene["id"] for scene in self.asked], list(answers.ITEMS))

    def test_voice_was_measured_after_the_last_script_change(self):
        self.assertEqual([clip["text"] for clip in answers.timings()], answers.spoken())

    def test_questions_and_captions_stay_long_enough_to_read(self):
        for scene in self.asked:
            self.assertGreaterEqual(scene["q"], len(scene["question"]) / answers.READ_SPEED, scene["id"])
            ends = [at for at, _ in scene["lines"][1:]] + [scene["dur"]]
            for (at, caption), end in zip(scene["lines"], ends):
                self.assertGreaterEqual(end - at, len(caption) / answers.READ_SPEED, caption)

    def test_every_question_has_a_drawing_and_sound(self):
        code = "".join(build_evaluation.read(HERE, name) for name in build_evaluation.CODE)
        self.assertEqual(re.findall(r"^BODY\['([\d-]+)'\]", code, re.M), list(answers.ITEMS))
        self.assertEqual(re.findall(r"^  '(\d-\d)':", code, re.M), list(answers.ITEMS))

    def test_basis_files_exist(self):
        for item in answers.ITEMS.values():
            for path in item["basis"]:
                self.assertTrue(os.path.exists(os.path.join(answers.ROOT, path)), path)

    def test_numbers_in_the_script_match_the_engine(self):
        """자막에 적은 숫자가 엔진을 실행한 값과 같다."""
        data = self.data
        self.assertEqual([len(data["paths"]["around"]) - 1, data["paths"]["short"]["out"].count("->")], [3, 2])
        self.assertEqual(data["paths"]["none"]["out"], "No path")
        self.assertEqual(len(data["ancestors"]["found"]), 5)
        self.assertEqual([len(query["hits"]) for query in data["queries"][:2]], [2, 2])
        self.assertEqual([data["hash"]["made"], data["hash"]["unique"]], [200, 200])
        self.assertEqual(data["hash"]["longer"], data["hash"]["digest"][:8])
        self.assertEqual([data["scan"]["total"], len(data["scan"]["found"])], [200, 3])
        self.assertEqual(data["growth"][1]["path"], data["growth"][0]["path"] * 10)
        self.assertEqual([size["search"] for size in data["growth"]], [100, 1000])
        self.assertEqual([round(row[3]) for row in data["bench"] if row[0] == "sorted"], [5, 591, 0])
        self.assertEqual([pair["parents"] is None for pair in data["pairs"]], [False, True, True])

    def test_priority_order_keeps_parents_first_where_plain_sort_does_not(self):
        parents = {commit["hash"]: commit["parents"] for commit in self.data["mixed"]["commits"]}

        def is_valid(order):
            return all(order.index(p) < order.index(h) for h in order for p in parents[h])

        self.assertEqual([is_valid(self.data["mixed"][name]) for name in ("log", "plain", "priority")], [True, False, True])

    def test_pages_link_to_each_other(self):
        site, repo = "https://newids.github.io/codyssey-b5-2/", "https://github.com/newids/codyssey-b5-2"
        others = {"player": ("video/", "evaluation/"), "video": ("", "evaluation/"), "evaluation": ("", "video/")}
        for folder, targets in others.items():
            html = build_evaluation.read(os.path.join(os.path.dirname(HERE), folder), "index.html")
            for target in (*(site + path for path in targets), repo):
                self.assertIn(f'href="{target}"', html, folder)

    def test_generated_html_is_up_to_date(self):
        """대본, 엔진, 장면을 고쳤다면 build_evaluation.py를 다시 실행해야 한다."""
        for name, render in build_evaluation.PAGES.items():
            self.assertTrue(build_evaluation.read(HERE, name) == render(), "python3 demo/evaluation/build_evaluation.py 를 다시 실행하세요")


if __name__ == "__main__":
    unittest.main()
