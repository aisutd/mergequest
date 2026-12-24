# MergeQuest architecture

This document separates what is **implemented** from what is **planned**.
Update it in the same commit as any change to the design.

## Goal

Keywords in, ranked beginner-friendly repositories out:

```
User keywords
   -> GitHub search          (find candidate repositories)
   -> Processing & filtering (clean the data, drop unsuitable repositories)
   -> Scoring & ranking      (order by how suitable each one is)
   -> Issue retrieval        (find "good first issue" style issues)
   -> Results shown to user
```

## Implemented

What happens when a user runs `python -m mergequest python cli`:

```
cli.py            reads the keywords and options
   -> recommend.py       decides how to search (all keywords, then any keyword)
   -> github_client.py   sends the search to GitHub, returns repositories
cli.py            prints the list, or a clear message if something failed
```

| Module | Responsibility |
|---|---|
| `mergequest/cli.py` | The command-line interface. Parses the keywords, `--language` and `--count`, prints results. Contains no search logic. |
| `mergequest/recommend.py` | Chooses repositories. Searches for all keywords first; if that returns fewer than requested, fills the rest from an any-keyword search, skipping duplicates. Scoring will be added here. |
| `mergequest/github_client.py` | The only module that contacts GitHub. Builds the search query with filters, sends it with `urllib`, follows pages of results, and converts failures into `GitHubError` types. |
| `mergequest/config.py` | Reads the optional `GITHUB_TOKEN` from the environment, and loads a `.env` file if one exists. |

### Search filters

GitHub applies these filters itself, as part of the search query:

| Filter | Query text | Why |
|---|---|---|
| Beginner issues exist | `good-first-issues:>0` | The core promise of MergeQuest |
| Some popularity | `stars:>50` | Screens out abandoned experiments |
| Recently active | `pushed:>` one year ago | Someone is there to review a contribution |
| Not archived | `archived:false` | Archived repositories accept no changes |
| Language (optional) | `language:python` | The user's choice |

### What happens when GitHub fails

Every failure becomes a `GitHubError`, so callers catch one family of errors:

| Situation | Error raised |
|---|---|
| Too many requests (HTTP 429, or 403 with no requests remaining) | `RateLimitError`, with the time the limit resets |
| Token rejected (HTTP 401) | `AuthenticationError` |
| No internet, timeout | `GitHubConnectionError` |
| GitHub server problem, invalid search, unreadable response | `GitHubError` |

An empty search is not an error; it returns an empty list.

Tests live in `tests/` and run with `python -m unittest discover -v`. They use
fake GitHub responses, so they need no internet.

## Planned

Each stage will be its own module, so it can be tested and replaced alone.

| Planned module | Responsibility |
|---|---|
| Scoring (in `recommend.py` or `scoring.py`) | Rule-based score with a per-factor breakdown, so every ranking can be explained |
| `issues.py` | Fetch issues labelled `good first issue` or `help wanted` for top candidates |
| API server | `POST /recommend`, as in the project blueprint |
| Web page, then browser extension | A box for interests and a results list |
| Semantic matching | Sentence embeddings (`all-MiniLM-L6-v2`) to re-rank by meaning; hybrid with the filters above |

## Design decisions

- **Standard library first.** Dependencies are added only when they solve a
  real problem, and each one is recorded here with its reason.
- **Secrets come from the environment.** `.env` is ignored by Git;
  `.env.example` documents which variables exist.
- **Keyword search first, semantic matching second.** This follows the
  project blueprint: a working keyword version comes before embeddings.
- **No database for the MVP.** Results are fetched live from GitHub.

## Dependencies

None beyond the Python standard library.
