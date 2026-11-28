import unittest

from mini_git.repository import RepoError
from tests.helpers import new_repo


class RepositoryTest(unittest.TestCase):
    def test_init_sets_main_head_and_user(self):
        repo = new_repo("Alice")
        self.assertEqual(repo.branches, {"main": None})
        self.assertEqual(repo.head, "main")
        self.assertIsNone(repo.head_commit)
        self.assertEqual(repo.user, "Alice")

    def test_commit_on_switched_branch_moves_only_that_branch(self):
        repo = new_repo()
        root = repo.commit("root")
        repo.create_branch("feature")
        repo.switch("feature")
        child = repo.commit("on feature")
        self.assertEqual(child.parents, (root.hash,))
        self.assertEqual(repo.branches["feature"], child.hash)
        self.assertEqual(repo.branches["main"], root.hash)
        self.assertEqual(child.branch, "feature")

    def test_branch_errors(self):
        repo = new_repo()
        repo.create_branch("dev")
        with self.assertRaisesRegex(RepoError, "Branch already exists: dev"):
            repo.create_branch("dev")
        with self.assertRaisesRegex(RepoError, "Unknown branch: nope"):
            repo.switch("nope")

    def test_sorted_log_by_date_and_author_with_stable_ties(self):
        repo = new_repo("Carol")
        c1 = repo.commit("one")
        repo.set_user("alice")
        c2 = repo.commit("two")
        repo.set_user("Bob")
        c3 = repo.commit("three")
        repo.set_user("Alice")
        c4 = repo.commit("four")
        by_date = [c.hash for c in repo.sorted_log("date")]
        by_author = [c.hash for c in repo.sorted_log("author")]
        self.assertEqual(by_date, [c1.hash, c2.hash, c3.hash, c4.hash])
        self.assertEqual(by_author, [c2.hash, c4.hash, c3.hash, c1.hash])
        with self.assertRaises(RepoError):
            repo.sorted_log("size")

    def test_unknown_commit_errors(self):
        repo = new_repo()
        c = repo.commit("x")
        with self.assertRaisesRegex(RepoError, "Unknown commit: zzz"):
            repo.path(c.hash, "zzz")
        with self.assertRaisesRegex(RepoError, "Unknown commit: zzz"):
            repo.ancestors("zzz")

    def test_merge_creates_two_parent_commit(self):
        repo = new_repo()
        root = repo.commit("root")
        repo.create_branch("feature")
        repo.switch("feature")
        f = repo.commit("feat")
        repo.switch("main")
        m = repo.commit("main work")
        merge = repo.merge("feature")
        self.assertEqual(merge.parents, (m.hash, f.hash))
        self.assertCountEqual([c.hash for c in repo.ancestors(merge.hash)], [m.hash, f.hash, root.hash])
        self.assertIsNone(repo.merge("feature"))  # 이미 조상
        log = [c.hash for c in repo.log()]
        self.assertEqual(log[-1], merge.hash)

    def test_merge_edge_cases(self):
        repo = new_repo()
        repo.create_branch("empty")
        with self.assertRaisesRegex(RepoError, "Unknown branch"):
            repo.merge("nope")
        with self.assertRaisesRegex(RepoError, "itself"):
            repo.merge("main")
        self.assertIsNone(repo.merge("empty"))
        repo.switch("empty")
        repo.commit("on empty")
        repo.create_branch("other")
        repo.switch("main")
        with self.assertRaisesRegex(RepoError, "no commits"):
            repo.merge("empty")


if __name__ == "__main__":
    unittest.main()
