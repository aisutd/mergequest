"""Tests for mergequest.config."""

import os
import tempfile
import unittest

from mergequest.config import get_github_token, load_env_file


class GetGithubTokenTests(unittest.TestCase):
    def test_returns_token_when_set(self):
        self.assertEqual(get_github_token({"GITHUB_TOKEN": "abc123"}), "abc123")

    def test_strips_surrounding_whitespace(self):
        self.assertEqual(get_github_token({"GITHUB_TOKEN": "  abc123\n"}), "abc123")

    def test_returns_none_when_missing(self):
        self.assertIsNone(get_github_token({}))

    def test_returns_none_when_blank(self):
        self.assertIsNone(get_github_token({"GITHUB_TOKEN": "   "}))


class LoadEnvFileTests(unittest.TestCase):
    def load(self, text, environ):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, ".env")
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
            return load_env_file(path, environ)

    def test_reads_settings_into_environment(self):
        environ = {}
        self.assertTrue(self.load("# a comment\n\nGITHUB_TOKEN=abc123\n", environ))
        self.assertEqual(environ, {"GITHUB_TOKEN": "abc123"})

    def test_strips_quotes_and_spaces(self):
        environ = {}
        self.load('GITHUB_TOKEN = "abc123" \n', environ)
        self.assertEqual(environ["GITHUB_TOKEN"], "abc123")

    def test_does_not_replace_existing_settings(self):
        environ = {"GITHUB_TOKEN": "from-terminal"}
        self.load("GITHUB_TOKEN=from-file\n", environ)
        self.assertEqual(environ["GITHUB_TOKEN"], "from-terminal")

    def test_ignores_lines_without_equals(self):
        environ = {}
        self.load("not a setting\n", environ)
        self.assertEqual(environ, {})

    def test_missing_file_returns_false(self):
        self.assertFalse(load_env_file("/no/such/folder/.env", {}))


if __name__ == "__main__":
    unittest.main()
