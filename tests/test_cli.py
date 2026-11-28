"""CLI 통합 테스트: 명세의 명령/에러 메시지와 결과 예시 시나리오."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

import main
from mini_git.commands import INVALID_ARGS, NOT_INITIALIZED, execute
from tests.helpers import new_session


def run(session, *lines):
    return [execute(session, line) for line in lines]


def first_hash(output: str) -> str:
    """'[main abc1234] msg' → 'abc1234'"""
    return output.split()[1].rstrip("]")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.s = new_session()

    def test_requires_init_and_rejects_unknown_command(self):
        self.assertEqual(execute(self.s, "log"), NOT_INITIALIZED)
        self.assertEqual(execute(self.s, "foo"), "Unknown command: foo")
        self.assertEqual(execute(self.s, ""), "")
        self.assertIn("init <user_name>", execute(self.s, "help"))

    def test_init_is_case_insensitive_and_accepts_quoted_name(self):
        out = execute(self.s, 'INIT "Alice Kim"')
        self.assertIn("Current branch: main", out)
        self.assertIn("Current user: Alice Kim", out)
        status = execute(self.s, "Status")
        self.assertIn("HEAD: (no commits)", status)
        self.assertEqual(execute(self.s, "init"), INVALID_ARGS)

    def test_example_scenario(self):
        out = run(
            self.s,
            'init "Alice"',
            'commit "Initial commit"',
            "branch feature",
            "switch feature",
            'commit "Add login feature"',
            "switch main",
            'commit "Add payment feature"',
        )
        root, login, pay = first_hash(out[1]), first_hash(out[4]), first_hash(out[6])
        self.assertTrue(out[4].startswith("[feature "))
        self.assertEqual(out[2], "Created branch: feature")
        self.assertEqual(out[3], "Switched to branch: feature")

        log = execute(self.s, "log").splitlines()
        self.assertEqual(log[0], f"commit {root} (Alice, 2024-01-15 09:00:00) [main]")
        self.assertIn(f"<- {root}", log[2])
        self.assertEqual(log[1], "Initial commit")

        self.assertEqual(execute(self.s, f"path {root} {pay}"), f"Path: {root} -> {pay}")
        self.assertEqual(execute(self.s, f"path {root.upper()} {pay}"), f"Path: {root} -> {pay}")
        self.assertEqual(execute(self.s, f"path {login} {pay}"), f"Path: {login} -> {root} -> {pay}")
        self.assertIn(root, execute(self.s, f"ancestors {pay}"))
        self.assertEqual(execute(self.s, f"ancestors {root}"), f"No ancestors of {root}")

        search = execute(self.s, 'search "login"')
        self.assertEqual(search, f"Found 1 commit:\n- {login}: Add login feature (Alice)")
        self.assertEqual(execute(self.s, "search nothing"), "Found 0 commits")

        by_date = execute(self.s, "log --sort-by=date").splitlines()
        self.assertEqual(by_date[0], f"commit {root} (Alice, 2024-01-15 09:00:00)")

    def test_author_search_and_sort(self):
        run(self.s, 'init "Bob"', 'commit "b1"', 'user "Alice"', 'commit "a1"')
        self.assertTrue(execute(self.s, "search --author=alice").startswith("Found 1 commit:"))
        self.assertTrue(execute(self.s, 'search "--author=Bob"').startswith("Found 1 commit:"))
        by_author = execute(self.s, "LOG --SORT-BY=AUTHOR").splitlines()
        self.assertIn("Alice", by_author[0])

    def test_error_messages(self):
        run(self.s, 'init "Alice"')
        self.assertEqual(execute(self.s, "log"), "No commits yet")
        self.assertEqual(execute(self.s, "log --sort-by=size"), INVALID_ARGS)
        self.assertEqual(execute(self.s, "log --sort-by=date"), "No commits yet")
        execute(self.s, 'commit "x"')
        cases = {
            'COMMIT "unclosed': INVALID_ARGS,
            "commit Add login": INVALID_ARGS,
            'commit ""': INVALID_ARGS,
            "switch nope": "Unknown branch: nope",
            "ancestors zzz": "Unknown commit: zzz",
            "path zzz yyy": "Unknown commit: zzz",
            "path onlyone": INVALID_ARGS,
            "log --sort-by=size": INVALID_ARGS,
            "log --oops": INVALID_ARGS,
            "log a b": INVALID_ARGS,
            "search": INVALID_ARGS,
            "search --author=": INVALID_ARGS,
            "search --bogus": INVALID_ARGS,
            "branch": INVALID_ARGS,
            "branch --x": INVALID_ARGS,
            'branch "a b"': INVALID_ARGS,
            "branch a=b": INVALID_ARGS,
            "switch": INVALID_ARGS,
            "ancestors": INVALID_ARGS,
            "status extra": INVALID_ARGS,
            "user": INVALID_ARGS,
            "merge": INVALID_ARGS,
            "merge nope": "Unknown branch: nope",
            "bench extra": INVALID_ARGS,
            "diff onlyone": INVALID_ARGS,
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(execute(self.s, line), expected)
        execute(self.s, "branch dev")
        self.assertEqual(execute(self.s, "branch dev"), "Branch already exists: dev")

    def test_no_path_between_disconnected_roots(self):
        out = run(self.s, 'init "A"', "branch orphan", 'commit "A"', "switch orphan", 'commit "B"')
        self.assertEqual(execute(self.s, f"path {first_hash(out[2])} {first_hash(out[4])}"), "No path")

    def test_merge_command(self):
        run(self.s, 'init "A"', 'commit "r"', "branch f", "switch f", 'commit "f1"', "switch main")
        self.assertEqual(execute(self.s, "merge f").splitlines()[0][:6], "[main ")
        self.assertEqual(execute(self.s, "merge f"), "Already up to date.")

    def test_diff_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b, e = (os.path.join(tmp, n) for n in ("a.txt", "b.txt", "e.txt"))
            for path, text in ((a, "1\nold\n3\n"), (b, "1\nnew\n3\n4\n"), (e, "")):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            self.assertEqual(execute(self.s, f"diff {a} {b}"), "  1\n- old\n+ new\n  3\n+ 4")
            self.assertEqual(execute(self.s, f"diff {e} {e}"), "(both files are empty)")
            self.assertTrue(execute(self.s, f"diff {a} {tmp}/none").startswith("File not found"))
            self.assertTrue(execute(self.s, f"diff {a} {tmp}").startswith("Cannot read file"))

    def test_bench_command(self):
        with mock.patch("mini_git.commands.run_benchmark", return_value=[("random", 10, "merge", 0.1)]):
            self.assertIn("| random | 10 | merge | 0.10 |", execute(self.s, "bench"))


class ReplTest(unittest.TestCase):
    def run_repl(self, text: str) -> str:
        buffer = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(text)), redirect_stdout(buffer):
            main.main()
        return buffer.getvalue()

    def test_repl_runs_until_quit(self):
        out = self.run_repl('init "Alice"\n\n# comment\ncommit "hi"\nquit\ncommit "never"\n')
        self.assertIn("mini-git> ", out)
        self.assertIn("] hi", out)
        self.assertIn("Bye.", out)
        self.assertNotIn("never\n[", out)

    def test_repl_exits_on_eof(self):
        self.assertIn("mini-git> ", self.run_repl("help\n"))


if __name__ == "__main__":
    unittest.main()
