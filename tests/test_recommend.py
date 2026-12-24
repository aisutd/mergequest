"""Tests for mergequest.recommend. A fake client is used, so no network is needed."""

import unittest

from mergequest.recommend import recommend_repositories


def repo(name):
    return {"full_name": name}


class FakeClient:
    """Returns one prepared list for the ALL search and another for the ANY search."""

    def __init__(self, all_results, any_results=()):
        self.all_results = list(all_results)
        self.any_results = list(any_results)
        self.calls = []

    def search_repositories(self, keywords, language=None, max_results=30, match_all=True):
        self.calls.append({"match_all": match_all, "language": language, "max_results": max_results})
        results = self.all_results if match_all else self.any_results
        return results[:max_results]


def names(repositories):
    return [r["full_name"] for r in repositories]


class RecommendRepositoriesTests(unittest.TestCase):
    def test_uses_only_strict_search_when_it_fills_the_list(self):
        client = FakeClient([repo("a"), repo("b")], [repo("z")])
        result = recommend_repositories(client, ["python", "cli"], count=2)
        self.assertEqual(names(result), ["a", "b"])
        self.assertEqual(len(client.calls), 1)

    def test_fills_remaining_places_from_broader_search(self):
        client = FakeClient([repo("a")], [repo("x"), repo("y"), repo("z")])
        result = recommend_repositories(client, ["python", "cli"], count=3)
        self.assertEqual(names(result), ["a", "x", "y"])

    def test_does_not_list_a_repository_twice(self):
        client = FakeClient([repo("a")], [repo("a"), repo("x")])
        result = recommend_repositories(client, ["python", "cli"], count=2)
        self.assertEqual(names(result), ["a", "x"])

    def test_single_keyword_never_runs_broader_search(self):
        client = FakeClient([], [repo("x")])
        self.assertEqual(recommend_repositories(client, ["python"], count=5), [])
        self.assertEqual(len(client.calls), 1)

    def test_returns_empty_list_when_nothing_matches(self):
        self.assertEqual(recommend_repositories(FakeClient([], []), ["a", "b"], count=5), [])

    def test_passes_language_to_both_searches(self):
        client = FakeClient([], [])
        recommend_repositories(client, ["a", "b"], language="rust", count=5)
        self.assertEqual([c["language"] for c in client.calls], ["rust", "rust"])


if __name__ == "__main__":
    unittest.main()
