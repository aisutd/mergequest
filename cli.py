"""The command-line interface: what runs when you type `python -m mergequest`.

It reads the keywords you typed, asks recommend.py for repositories, and
prints them. It contains no search logic of its own.
"""

import argparse
import sys

from mergequest.config import load_env_file
from mergequest.github_client import GitHubClient, GitHubError
from mergequest.recommend import recommend_repositories

DEFAULT_COUNT = 5
DESCRIPTION_LIMIT = 100


def format_repository(number, repo):
    """Return the lines of text shown for one repository."""
    description = (repo.get("description") or "No description.").strip()
    if len(description) > DESCRIPTION_LIMIT:
        description = description[: DESCRIPTION_LIMIT - 3].rstrip() + "..."
    last_push = (repo.get("pushed_at") or "")[:10] or "unknown"
    return "\n".join(
        [
            f"{number}. {repo.get('full_name', 'unknown')}",
            f"   {description}",
            f"   Language: {repo.get('language') or 'unknown'}"
            f" | Stars: {repo.get('stargazers_count', 0):,}"
            f" | Last code change: {last_push}",
            f"   {repo.get('html_url', '')}",
        ]
    )


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python -m mergequest",
        description="Find beginner-friendly open-source repositories on GitHub.",
    )
    parser.add_argument(
        "keywords",
        nargs="+",
        help='1 to 3 interests, e.g. python cli "machine learning"',
    )
    parser.add_argument("--language", help="only this programming language, e.g. python")
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"how many repositories to show (default {DEFAULT_COUNT})",
    )
    return parser


def main(argv=None, client=None, out=None):
    """Run the command. Returns 0 on success and 1 on any failure.

    `client` and `out` exist so tests can pass a fake GitHub client and
    capture the printed text.
    """
    if out is None:
        out = sys.stdout
        # Some Windows terminals cannot print emoji found in descriptions.
        # Show a "?" in their place rather than crashing.
        if hasattr(out, "reconfigure"):
            out.reconfigure(errors="replace")
    args = build_parser().parse_args(argv)
    if args.count < 1:
        print("--count must be at least 1.", file=out)
        return 1

    if client is None:
        load_env_file()  # Picks up GITHUB_TOKEN from a .env file, if there is one.
        client = GitHubClient()

    try:
        repositories = recommend_repositories(
            client, args.keywords, language=args.language, count=args.count
        )
    except ValueError as error:  # Bad input, such as four keywords.
        print(error, file=out)
        return 1
    except GitHubError as error:  # Anything that went wrong talking to GitHub.
        print(f"Search failed: {error}", file=out)
        return 1

    if not repositories:
        print("No beginner-friendly repositories matched. Try broader keywords.", file=out)
        return 0

    noun = "repository" if len(repositories) == 1 else "repositories"
    print(f"Top {len(repositories)} beginner-friendly {noun}:\n", file=out)
    for number, repo in enumerate(repositories, start=1):
        print(format_repository(number, repo) + "\n", file=out)
    return 0
