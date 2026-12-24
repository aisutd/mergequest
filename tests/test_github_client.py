"""Tests for mergequest.github_client.

No test here touches the network. Each one gives the client a fake "opener"
that returns a prepared response or raises a prepared error.
"""

import datetime
import io
import json
import unittest
import urllib.error
import urllib.parse

from mergequest.github_client import (
    AuthenticationError,
    GitHubClient,
    GitHubConnectionError,
    GitHubError,
    RateLimitError,
    build_search_query,
)


class FakeResponse:
    """Stands in for the object urllib returns from a successful request."""

    def __init__(self, body):
        self._body = body if isinstance(body, bytes) else json.dumps(body).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class FakeOpener:
    """Returns prepared responses in order and records every request made."""

    def __init__(self, *responses):
        self._responses = list(responses)
        self.requests = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        response = self._responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return FakeResponse(response)

    def params(self, index):
        """The query-string parameters of the request at `index`."""
        query = urllib.parse.urlparse(self.requests[index].full_url).query
        return {key: values[0] for key, values in urllib.parse.parse_qs(query).items()}


def http_error(status, headers=None):
    return urllib.error.HTTPError(
        "https://api.github.com/x", status, "error", headers or {}, io.BytesIO(b"{}")
    )


def repos(count, start=0):
    return [{"full_name": f"owner/repo{i}"} for i in range(start, start + count)]


class BuildSearchQueryTests(unittest.TestCase):
    def test_default_query_has_keywords_and_beginner_filters(self):
        self.assertEqual(
            build_search_query(["python", "cli"]),
            "python cli in:name,description,topics archived:false "
            "good-first-issues:>0 stars:>50",
        )

    def test_quotes_multi_word_keywords(self):
        self.assertIn('"machine learning"', build_search_query(["machine learning"]))

    def test_ignores_blank_keywords(self):
        self.assertTrue(build_search_query(["python", "  ", ""]).startswith("python in:"))

    def test_rejects_no_keywords(self):
        with self.assertRaises(ValueError):
            build_search_query(["", "  "])

    def test_rejects_more_than_three_keywords(self):
        with self.assertRaises(ValueError):
            build_search_query(["a", "b", "c", "d"])

    def test_adds_language_filter(self):
        self.assertTrue(build_search_query(["cli"], language="Python").endswith("language:Python"))

    def test_quotes_multi_word_language(self):
        self.assertIn('language:"Jupyter Notebook"', build_search_query(["ml"], language="Jupyter Notebook"))

    def test_adds_pushed_after_filter(self):
        self.assertIn("pushed:>2026-01-01", build_search_query(["cli"], pushed_after="2026-01-01"))

    def test_match_any_joins_keywords_with_or(self):
        query = build_search_query(["python", "machine learning", "cli"], match_all=False)
        self.assertTrue(query.startswith('python OR "machine learning" OR cli in:'))

    def test_filters_can_be_turned_off(self):
        query = build_search_query(["cli"], min_stars=0, beginner_friendly=False)
        self.assertEqual(query, "cli in:name,description,topics archived:false")


class SearchRepositoriesTests(unittest.TestCase):
    def test_returns_items_from_github(self):
        opener = FakeOpener({"items": repos(2)})
        result = GitHubClient(token="", opener=opener).search_repositories(["python"])
        self.assertEqual([r["full_name"] for r in result], ["owner/repo0", "owner/repo1"])

    def test_empty_results_return_empty_list(self):
        opener = FakeOpener({"items": []})
        self.assertEqual(GitHubClient(token="", opener=opener).search_repositories(["zzz"]), [])

    def test_follows_pages_until_enough_results(self):
        opener = FakeOpener({"items": repos(100)}, {"items": repos(100, start=100)})
        result = GitHubClient(token="", opener=opener).search_repositories(
            ["python"], max_results=150
        )
        self.assertEqual(len(result), 150)
        self.assertEqual(opener.params(0)["page"], "1")
        self.assertEqual(opener.params(1)["page"], "2")

    def test_stops_when_github_runs_out_of_results(self):
        opener = FakeOpener({"items": repos(100)}, {"items": repos(5, start=100)})
        result = GitHubClient(token="", opener=opener).search_repositories(
            ["python"], max_results=300
        )
        self.assertEqual(len(result), 105)
        self.assertEqual(len(opener.requests), 2)

    def test_only_asks_for_recently_active_repositories(self):
        opener = FakeOpener({"items": []})
        GitHubClient(token="", opener=opener).search_repositories(
            ["python"], today=datetime.date(2026, 12, 23)
        )
        self.assertIn("pushed:>2025-12-23", opener.params(0)["q"])

    def test_passes_language_to_query(self):
        opener = FakeOpener({"items": []})
        GitHubClient(token="", opener=opener).search_repositories(["cli"], language="rust")
        self.assertIn("language:rust", opener.params(0)["q"])

    def test_sends_token_when_present(self):
        opener = FakeOpener({"items": []})
        GitHubClient(token="secret", opener=opener).search_repositories(["python"])
        self.assertEqual(opener.requests[0].get_header("Authorization"), "Bearer secret")

    def test_sends_no_authorization_header_without_token(self):
        opener = FakeOpener({"items": []})
        GitHubClient(token="", opener=opener).search_repositories(["python"])
        self.assertIsNone(opener.requests[0].get_header("Authorization"))


class ErrorHandlingTests(unittest.TestCase):
    def search(self, response):
        return GitHubClient(token="", opener=FakeOpener(response)).search_repositories(["python"])

    def test_bad_token_raises_authentication_error(self):
        with self.assertRaises(AuthenticationError):
            self.search(http_error(401))

    def test_rate_limit_raises_rate_limit_error_with_reset_time(self):
        headers = {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1700000000"}
        with self.assertRaises(RateLimitError) as caught:
            self.search(http_error(403, headers))
        self.assertEqual(caught.exception.reset_at, 1700000000)

    def test_429_raises_rate_limit_error(self):
        with self.assertRaises(RateLimitError):
            self.search(http_error(429))

    def test_plain_403_is_not_treated_as_rate_limit(self):
        with self.assertRaises(GitHubError) as caught:
            self.search(http_error(403))
        self.assertNotIsInstance(caught.exception, RateLimitError)

    def test_network_failure_raises_connection_error(self):
        with self.assertRaises(GitHubConnectionError):
            self.search(urllib.error.URLError("no internet"))

    def test_timeout_raises_connection_error(self):
        with self.assertRaises(GitHubConnectionError):
            self.search(TimeoutError())

    def test_server_error_raises_github_error(self):
        with self.assertRaises(GitHubError):
            self.search(http_error(503))

    def test_invalid_json_raises_github_error(self):
        with self.assertRaises(GitHubError):
            self.search(b"<html>not json</html>")

    def test_unexpected_shape_raises_github_error(self):
        with self.assertRaises(GitHubError):
            self.search({"message": "something else"})


if __name__ == "__main__":
    unittest.main()
