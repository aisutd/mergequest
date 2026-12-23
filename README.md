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
| GitHub repository search | Not started |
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
cp .env.example .env    # then edit .env and paste your token
```

Never commit `.env`. It is listed in `.gitignore`.

## Running the tests

```bash
python -m unittest discover -v
```

## Project layout

```
mergequest/        Application package
  config.py        Reads settings (the GitHub token) from the environment
tests/             Unit tests, one file per module
ARCHITECTURE.md    How the system is designed and what is built so far
```

`docker-compose.yml` is a placeholder from the initial project setup and is
not used by the application.

## Documentation

See [ARCHITECTURE.md](ARCHITECTURE.md) for the design, data flow, and roadmap.
