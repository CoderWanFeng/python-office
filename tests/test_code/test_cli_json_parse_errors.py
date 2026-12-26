# -*- coding: utf-8 -*-
"""The documented --json contract also applies to rejected CLI arguments."""
import contextlib
import io
import json
import unittest
from unittest import mock

from office.cli.main import main


class JsonParseErrors(unittest.TestCase):
    def capture(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch("office.cli.main.dispatch") as dispatch:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                try:
                    code = main(argv)
                except SystemExit as exc:
                    code = exc.code
            dispatch.assert_not_called()
        return code, stdout.getvalue(), stderr.getvalue()

    def assert_json_error(self, argv, message="invalid arguments (see stderr)"):
        code, stdout, stderr = self.capture(argv)
        self.assertEqual(code, 2)
        self.assertEqual(len(stdout.splitlines()), 1)
        self.assertEqual(json.loads(stdout), {"ok": False, "error": message})
        self.assertTrue(stderr)

    def test_invalid_command_global_json(self):
        self.assert_json_error(["--json", "pdf", "not-a-command"])

    def test_required_argument_missing_command_json(self):
        self.assert_json_error(["pdf", "merge2pdf", "--json"])

    def test_invalid_option_type_json(self):
        self.assert_json_error(["--json", "excel", "fake2excel", "--rows", "bad"])

    def test_unrecognized_argument_json(self):
        self.assert_json_error(["pdf", "merge2pdf", "a.pdf", "--json", "--not-an-option"])

    def test_no_module_json(self):
        self.assert_json_error(["--json"], "module is required")

    def test_text_mode_preserves_parse_error(self):
        code, stdout, stderr = self.capture(["pdf", "not-a-command"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("invalid choice", stderr)

    def test_help_still_human_readable(self):
        code, stdout, stderr = self.capture(["--json", "--help"])
        self.assertEqual(code, 0)
        self.assertIn("usage:", stdout)
        self.assertEqual(stderr, "")

    def test_literal_json_after_end_of_options_keeps_text_error(self):
        code, stdout, stderr = self.capture(["pdf", "split4pdf", "--", "a.pdf", "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("unrecognized arguments", stderr)


if __name__ == "__main__":
    unittest.main()
