"""Tests for mergequest.cli. A fake client is used, so no network is needed."""

import io
import unittest

from mergequest.cli import format_repository, main
from mergequest.github_client import RateLimitError

REPO = {
    "full_name": "octo/tool",
    "description": "A small command-line tool.",
    "language": "Python",
    "stargazers_count": 1234,
    "pushed_at": "2026-12-01T10:00:00Z",
    "html_url": "https://github.com/octo/tool",
}


class FakeClient:
    """Stands in for GitHubClient: returns prepared results or raises an error."""

    def __init__(self, result=None, error=None):
        self.result = result or []
        self.error = error
        self.calls = []

    def search_repositories(self, keywords, language=None, max_results=30, match_all=True):
        self.calls.append((keywords, language, max_results))
        if self.error:
            raise self.error
        return self.result


def run(argv, client):
    out = io.StringIO()
    code = main(argv, client=client, out=out)
    return code, out.getvalue()


class FormatRepositoryTests(unittest.TestCase):
    def test_shows_name_stars_language_date_and_link(self):
        text = format_repository(1, REPO)
        self.assertIn("1. octo/tool", text)
        self.assertIn("Stars: 1,234", text)
        self.assertIn("Language: Python", text)
        self.assertIn("Last code change: 2026-12-01", text)
        self.assertIn("https://github.com/octo/tool", text)

    def test_handles_missing_fields(self):
        text = format_repository(1, {"full_name": "a/b", "description": None, "language": None})
        self.assertIn("No description.", text)
        self.assertIn("Language: unknown", text)

    def test_shortens_long_descriptions(self):
        text = format_repository(1, dict(REPO, description="x" * 300))
        self.assertIn("...", text)
        self.assertNotIn("x" * 101, text)


class MainTests(unittest.TestCase):
    def test_prints_results_and_returns_zero(self):
        code, output = run(["python", "cli"], FakeClient([REPO]))
        self.assertEqual(code, 0)
        self.assertIn("octo/tool", output)

    def test_passes_keywords_language_and_count_to_client(self):
        client = FakeClient([REPO])
        run(["python", "machine learning", "--language", "python", "--count", "3"], client)
        self.assertEqual(client.calls[0], (["python", "machine learning"], "python", 3))

    def test_shows_five_by_default(self):
        client = FakeClient([REPO])
        run(["python"], client)
        self.assertEqual(client.calls[0][2], 5)

    def test_no_results_prints_a_hint(self):
        code, output = run(["zzz"], FakeClient([]))
        self.assertEqual(code, 0)
        self.assertIn("Try broader keywords", output)

    def test_github_failure_prints_message_and_returns_one(self):
        code, output = run(["python"], FakeClient(error=RateLimitError("GitHub rate limit reached.")))
        self.assertEqual(code, 1)
        self.assertIn("Search failed: GitHub rate limit reached.", output)

    def test_bad_input_prints_message_and_returns_one(self):
        code, output = run(["a"], FakeClient(error=ValueError("Enter at most 3 keywords.")))
        self.assertEqual(code, 1)
        self.assertIn("Enter at most 3 keywords.", output)

    def test_rejects_count_below_one(self):
        code, _ = run(["python", "--count", "0"], FakeClient([REPO]))
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
