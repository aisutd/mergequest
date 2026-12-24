# MergeQuest

MergeQuest helps students and beginner developers find open-source GitHub
repositories where they can realistically make a first contribution.

A user enters up to three keywords (for example `python`, `machine learning`,
`cli`). MergeQuest searches GitHub, evaluates the repositories it finds, and
returns a ranked list with beginner-friendly issues to start on.

## Status

Early development. This table is kept in step with the code, not the plan.

| Capability | Status |
|---|---|
| Project skeleton, configuration, test runner | Implemented |
| GitHub repository search (code only, no user-facing command yet) | Implemented |
| Repository filtering and scoring | Not started |
| Beginner-friendly issue retrieval | Not started |
| Web interface | Not started |

## Requirements

- Python 3.10 or newer
- No third-party packages yet

## Setup

```bash
git clone https://github.com/aisutd/mergequest.git
cd mergequest
git checkout David
```

Optionally add a GitHub token, which raises GitHub's rate limits:

```bash
export GITHUB_TOKEN=your_token_here        # macOS / Linux
```

MergeQuest does not read a `.env` file yet; that is planned. If you create
one from `.env.example`, never commit it. It is listed in `.gitignore`.

## Trying the GitHub search

From the project folder, start Python (`python3`) and run:

```python
from mergequest.github_client import GitHubClient

for repo in GitHubClient().search_repositories(["python", "cli"], max_results=5):
    print(repo["full_name"], repo["stargazers_count"])
```

## Running the tests

```bash
python -m unittest discover -v
```

## Project layout

```
mergequest/        Application package
  config.py        Reads settings (the GitHub token) from the environment
  github_client.py Searches GitHub and handles paging and errors
tests/             Unit tests, one file per module
ARCHITECTURE.md    How the system is designed and what is built so far
```

`docker-compose.yml` is a placeholder from the initial project setup and is
not used by the application.

## Documentation

See [ARCHITECTURE.md](ARCHITECTURE.md) for the design, data flow, and roadmap.
