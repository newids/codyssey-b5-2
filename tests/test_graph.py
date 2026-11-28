import unittest
from datetime import datetime

from mini_git import graph
from mini_git.commit import Commit, make_hash
from tests.helpers import new_repo

T0 = datetime(2024, 1, 1)


def make_commits(spec: dict[str, tuple[str, ...]]) -> dict[str, Commit]:
    """{'hash': (parents...)} → commits dict. 삽입 순서가 seq."""
    return {
        h: Commit(h, h, "A", T0, parents, seq, "main")
        for seq, (h, parents) in enumerate(spec.items())
    }


def assert_parents_first(test, commits, order):
    position = {h: i for i, h in enumerate(order)}
    for h, c in commits.items():
        for p in c.parents:
            test.assertLess(position[p], position[h])


class TopologicalOrderTest(unittest.TestCase):
    def test_parents_always_before_children_even_if_inserted_out_of_order(self):
        # 자식이 먼저 들어가 있어도(seq가 작아도) 부모가 먼저 나와야 한다
        commits = make_commits({"d": ("b", "c"), "b": ("a",), "c": ("a",), "a": ()})
        order = graph.topological_order(commits)
        assert_parents_first(self, commits, order)
        self.assertEqual(order[0], "a")
        self.assertEqual(order[-1], "d")

    def test_ties_broken_by_creation_seq(self):
        commits = make_commits({"r": (), "x": ("r",), "y": ("r",)})
        self.assertEqual(graph.topological_order(commits), ["r", "x", "y"])

    def test_custom_priority_keeps_parents_first(self):
        # 작성자 순 우선이지만 부모-자식 선후는 지킨다: Bob의 루트가 Alice 자식보다 먼저
        commits = {
            "r": Commit("r", "r", "Bob", T0, (), 0, "main"),
            "x": Commit("x", "x", "Carol", T0, ("r",), 1, "main"),
            "y": Commit("y", "y", "Alice", T0, ("r",), 2, "main"),
        }
        order = graph.topological_order(commits, priority=lambda c: c.author)
        self.assertEqual(order, ["r", "y", "x"])

    def test_cycle_is_detected(self):
        commits = make_commits({"a": ("b",), "b": ("a",)})
        with self.assertRaises(graph.CycleError):
            graph.topological_order(commits)


class ShortestPathTest(unittest.TestCase):
    def test_undirected_path_through_common_ancestor(self):
        commits = make_commits({"r": (), "x": ("r",), "y": ("r",)})
        self.assertEqual(graph.shortest_path(commits, "x", "y"), ["x", "r", "y"])

    def test_lexicographically_smallest_among_equal_length_paths(self):
        # s 에서 g 로 가는 길이 2 경로: s->b->g, s->a->g  → a가 사전순 최소
        commits = make_commits({"s": (), "b": ("s",), "a": ("s",), "g": ("a", "b")})
        self.assertEqual(graph.shortest_path(commits, "s", "g"), ["s", "a", "g"])
        self.assertEqual(graph.shortest_path(commits, "g", "s"), ["g", "a", "s"])

    def test_first_differing_position_decides(self):
        # s->c->z->g 와 s->d->a->g : 두 번째 칸 c < d 이므로 c 경로
        commits = make_commits(
            {"s": (), "c": ("s",), "d": ("s",), "z": ("c",), "a": ("d",), "g": ("z", "a")}
        )
        self.assertEqual(graph.shortest_path(commits, "s", "g"), ["s", "c", "z", "g"])

    def test_same_commit_and_no_path(self):
        commits = make_commits({"a": (), "b": ()})
        self.assertEqual(graph.shortest_path(commits, "a", "a"), ["a"])
        self.assertIsNone(graph.shortest_path(commits, "a", "b"))

    def test_directed_variant_only_follows_parents(self):
        commits = make_commits({"r": (), "x": ("r",), "y": ("r",)})
        self.assertEqual(graph.directed_shortest_path(commits, "x", "r"), ["x", "r"])
        self.assertIsNone(graph.directed_shortest_path(commits, "r", "x"))
        self.assertIsNone(graph.directed_shortest_path(commits, "x", "y"))


class AncestorsTest(unittest.TestCase):
    def test_diamond_ancestors_without_duplicates(self):
        commits = make_commits({"a": (), "b": ("a",), "c": ("a",), "d": ("b", "c")})
        result = graph.ancestors(commits, "d")
        self.assertCountEqual(result, ["a", "b", "c"])
        self.assertEqual(len(result), len(set(result)))
        self.assertEqual(graph.ancestors(commits, "a"), [])

    def test_is_ancestor(self):
        commits = make_commits({"a": (), "b": ("a",)})
        self.assertTrue(graph.is_ancestor(commits, "a", "b"))
        self.assertFalse(graph.is_ancestor(commits, "b", "a"))


class HashTest(unittest.TestCase):
    def test_hash_is_unique_and_reproducible(self):
        repo1, repo2 = new_repo(), new_repo()
        hashes1 = [repo1.commit("same").hash for _ in range(200)]
        hashes2 = [repo2.commit("same").hash for _ in range(200)]
        self.assertEqual(len(set(hashes1)), 200)
        self.assertEqual(hashes1, hashes2)

    def test_collision_extends_length(self):
        first = make_hash(0, "A", "m", {})
        fake_existing = {first: None}
        self.assertEqual(len(make_hash(0, "A", "m", fake_existing)), len(first) + 1)


if __name__ == "__main__":
    unittest.main()
