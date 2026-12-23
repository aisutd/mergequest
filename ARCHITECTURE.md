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

| Module | Responsibility |
|---|---|
| `mergequest/config.py` | Reads the optional `GITHUB_TOKEN` from the environment. Returns `None` when it is missing, because anonymous GitHub access is allowed. |

Tests live in `tests/` and run with `python -m unittest discover -v`.

## Planned

Each stage will be its own module, so it can be tested and replaced alone.

| Planned module | Responsibility |
|---|---|
| `github_client.py` | All communication with the GitHub REST API: search, pagination, rate limits, errors |
| `processing.py` | Turn raw API responses into simple repository records; filter out archived, stale, or forked repositories |
| `scoring.py` | Rule-based score with a per-factor breakdown, so every ranking can be explained |
| `issues.py` | Fetch issues labelled `good first issue` or `help wanted` for top candidates |
| `pipeline.py` | Connect the stages: keywords in, ranked results out |
| Web interface | A form for keywords and a results page |

## Design decisions

- **Standard library first.** Dependencies are added only when they solve a
  real problem, and each one is recorded here with its reason.
- **Secrets come from the environment.** `.env` is ignored by Git;
  `.env.example` documents which variables exist.
- **Rule-based ranking before machine learning.** Semantic search with
  sentence embeddings is a possible later improvement, to be added only if
  keyword relevance proves too weak in testing.
- **No database for the MVP.** Results are fetched live from GitHub.

## Dependencies

None beyond the Python standard library.
