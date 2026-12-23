"""Tests for mergequest.config."""

import unittest

from mergequest.config import get_github_token


class GetGithubTokenTests(unittest.TestCase):
    def test_returns_token_when_set(self):
        self.assertEqual(get_github_token({"GITHUB_TOKEN": "abc123"}), "abc123")

    def test_strips_surrounding_whitespace(self):
        self.assertEqual(get_github_token({"GITHUB_TOKEN": "  abc123\n"}), "abc123")

    def test_returns_none_when_missing(self):
        self.assertIsNone(get_github_token({}))

    def test_returns_none_when_blank(self):
        self.assertIsNone(get_github_token({"GITHUB_TOKEN": "   "}))


if __name__ == "__main__":
    unittest.main()
