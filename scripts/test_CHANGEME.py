import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("CHANGEME.py")
spec = importlib.util.spec_from_file_location("cli", SCRIPT)
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


def commands(parser=None, path=()):
    """Every command and subcommand, read from the parser so new ones are covered."""
    parser = parser or cli.build_parser()
    yield path, parser
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for name, child in action.choices.items():
                yield from commands(child, (*path, name))


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def run_cli(self, *args):
        # A clean environment: the developer's own config and credentials must not leak in.
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=30,
                              env={"HOME": self.home, "PATH": os.environ["PATH"]})


class Contract(Base):
    """The house CLI standard (AGENTS.md). Keep these when the example commands go."""

    def test_version(self):
        self.assertEqual(self.run_cli("--version").stdout, f"{cli.NAME} {cli.VERSION}\n")

    def test_every_command_has_help(self):
        for path, parser in commands():
            done = self.run_cli(*path, "--help")
            self.assertEqual((done.returncode, done.stderr), (0, ""), path)
            for action in parser._actions:
                if action.option_strings:
                    self.assertTrue(action.help, f"{path} {action.option_strings} has no help text")
        self.assertIn("examples:", self.run_cli("--help").stdout)
        self.assertIn("exit codes:", self.run_cli("--help").stdout)

    def test_no_abbreviated_options(self):
        for path, parser in commands():
            self.assertFalse(parser.allow_abbrev, f"{path}: --js must not mean --json")

    def test_wrong_usage_exits_2_with_empty_stdout(self):
        for args in ((), ("no-such-command",), ("--no-such-option",)):
            done = self.run_cli(*args)
            self.assertEqual((done.returncode, done.stdout), (2, ""), args)

    def test_bad_config_is_one_clear_line(self):
        bad = Path(self.home, "bad.toml")
        for text in ("typo = 1", "not toml"):
            bad.write_text(text)
            done = self.run_cli("--config", str(bad), "list")
            self.assertEqual((done.returncode, done.stdout), (1, ""))
            self.assertRegex(done.stderr, rf"\A{cli.NAME}: .*bad\.toml: .*\n\Z")


class Commands(Base):
    def test_list_json(self):
        self.assertEqual(json.loads(self.run_cli("list", "--json").stdout), {"items": ["first", "second"]})

    def test_remove_needs_yes_without_a_terminal(self):
        done = self.run_cli("remove", "first")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("--yes", done.stderr)
        self.assertEqual(self.run_cli("remove", "first", "--yes").stdout, "removed first\n")


if __name__ == "__main__":
    unittest.main()
