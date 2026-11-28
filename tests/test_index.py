import unittest

from mini_git.inverted_index import InvertedIndex, intersect, tokenize
from tests.helpers import new_repo


class InvertedIndexTest(unittest.TestCase):
    def test_tokenize_splits_on_whitespace_and_lowercases(self):
        self.assertEqual(tokenize("Add  LOGIN feature"), ["add", "login", "feature"])

    def test_repeated_word_is_indexed_once(self):
        index = InvertedIndex()
        for token in tokenize("fix fix bug"):
            index.add(token, "h1")
        self.assertEqual(index.lookup("fix"), ["h1"])

    def test_lookup_missing_returns_empty_and_copy(self):
        index = InvertedIndex()
        index.add("a", "h1")
        self.assertEqual(index.lookup("zzz"), [])
        index.lookup("a").append("hacked")
        self.assertEqual(index.lookup("a"), ["h1"])

    def test_intersect_keeps_first_list_order(self):
        self.assertEqual(intersect([["a", "b", "c"], ["c", "a"]]), ["a", "c"])
        self.assertEqual(intersect([]), [])

    def test_commit_updates_keyword_and_author_index_immediately(self):
        repo = new_repo("Alice")
        c1 = repo.commit("Add login feature")
        repo.set_user("Bob")
        c2 = repo.commit("Fix login bug")
        self.assertEqual(repo.keyword_index.lookup("login"), [c1.hash, c2.hash])
        self.assertEqual([c.hash for c in repo.search_keyword("LOGIN")], [c1.hash, c2.hash])
        self.assertEqual([c.hash for c in repo.search_keyword("login bug")], [c2.hash])
        self.assertEqual([c.hash for c in repo.search_author("bob")], [c2.hash])
        self.assertEqual(repo.search_keyword("nothing"), [])


if __name__ == "__main__":
    unittest.main()
