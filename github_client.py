"""Talks to the GitHub REST API.

This is the only module that sends requests to GitHub. Everything else in
MergeQuest calls the functions here, so API details (URLs, headers, paging,
error codes) live in one place.

It uses urllib from Python's standard library, so there is nothing to install.
"""

import json
import urllib.error
import urllib.parse
import urllib.request

from mergequest.config import get_github_token

API_URL = "https://api.github.com"
MAX_KEYWORDS = 3
MAX_PER_PAGE = 100  # GitHub never returns more than 100 results per page.
TIMEOUT_SECONDS = 10


class GitHubError(Exception):
    """Any problem talking to GitHub. The more specific errors extend this."""


class RateLimitError(GitHubError):
    """GitHub says we sent too many requests. Try again after `reset_at`."""

    def __init__(self, message, reset_at=None):
        super().__init__(message)
        self.reset_at = reset_at  # Unix timestamp (seconds), or None if unknown.


class AuthenticationError(GitHubError):
    """The GitHub token was rejected (wrong, expired, or revoked)."""


class GitHubConnectionError(GitHubError):
    """GitHub could not be reached (no internet, timeout, DNS failure)."""


def build_search_query(keywords):
    """Turn the user's keywords into a GitHub search query string.

    ["python", "machine learning"] becomes
    'python "machine learning" in:name,description,topics archived:false'

    - Multi-word keywords are wrapped in quotes so GitHub treats them as a phrase.
    - "in:name,description,topics" says where to look for the keywords.
    - "archived:false" skips read-only repositories nobody can contribute to.
    """
    cleaned = [k.strip() for k in keywords if k and k.strip()]
    if not cleaned:
        raise ValueError("Enter at least one keyword.")
    if len(cleaned) > MAX_KEYWORDS:
        raise ValueError(f"Enter at most {MAX_KEYWORDS} keywords.")

    terms = []
    for keyword in cleaned:
        keyword = keyword.replace('"', "")
        terms.append(f'"{keyword}"' if " " in keyword else keyword)
    return " ".join(terms) + " in:name,description,topics archived:false"


class GitHubClient:
    """Sends requests to GitHub and turns failures into clear errors.

    `token` defaults to the GITHUB_TOKEN environment variable (may be None).
    `opener` is the function that performs the HTTP request. It defaults to
    urllib's real one; tests pass a fake so no network is needed.
    """

    def __init__(self, token=None, opener=None):
        self.token = token if token is not None else get_github_token()
        self._open = opener or urllib.request.urlopen

    def search_repositories(self, keywords, max_results=30):
        """Return up to `max_results` repositories matching the keywords.

        Each repository is a dict exactly as GitHub sends it (name, stars,
        language, and so on). Results come back most-starred first.

        GitHub sends results one "page" at a time, so this keeps asking for
        the next page until it has enough or GitHub runs out.
        """
        query = build_search_query(keywords)
        per_page = min(max_results, MAX_PER_PAGE)
        repositories = []
        page = 1

        while len(repositories) < max_results:
            data = self._get(
                "/search/repositories",
                {
                    "q": query,
                    "sort": "stars",
                    "order": "desc",
                    "per_page": per_page,
                    "page": page,
                },
            )
            items = data.get("items") if isinstance(data, dict) else None
            if not isinstance(items, list):
                raise GitHubError("GitHub sent a response in an unexpected format.")
            repositories.extend(items)
            if len(items) < per_page:
                break  # A short page means there are no more results.
            page += 1

        return repositories[:max_results]

    def _headers(self):
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "mergequest",  # GitHub rejects requests without one.
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get(self, path, params):
        """Send one GET request and return the decoded JSON response."""
        url = f"{API_URL}{path}?{urllib.parse.urlencode(params)}"
        request = urllib.request.Request(url, headers=self._headers())

        try:
            with self._open(request, timeout=TIMEOUT_SECONDS) as response:
                body = response.read()
        except urllib.error.HTTPError as error:
            # GitHub answered, but with an error status code (4xx or 5xx).
            raise self._error_from_status(error) from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            # No answer at all: offline, timeout, DNS failure.
            raise GitHubConnectionError(
                "Could not reach GitHub. Check your internet connection."
            ) from error

        try:
            return json.loads(body)
        except ValueError as error:
            raise GitHubError("GitHub sent a response that is not valid JSON.") from error

    @staticmethod
    def _error_from_status(error):
        """Pick the right GitHubError for an HTTP error status."""
        status = error.code
        headers = error.headers or {}

        if status == 401:
            return AuthenticationError(
                "GitHub rejected the token. Check GITHUB_TOKEN or remove it."
            )

        out_of_requests = headers.get("X-RateLimit-Remaining") == "0"
        if status == 429 or (status == 403 and (out_of_requests or headers.get("Retry-After"))):
            reset = headers.get("X-RateLimit-Reset")
            reset_at = int(reset) if reset and reset.isdigit() else None
            return RateLimitError(
                "GitHub rate limit reached. Wait a minute and try again.", reset_at
            )

        if status == 422:
            return GitHubError("GitHub could not understand the search. Try different keywords.")
        if status >= 500:
            return GitHubError("GitHub is having problems right now. Try again shortly.")
        return GitHubError(f"GitHub returned an unexpected error (HTTP {status}).")
