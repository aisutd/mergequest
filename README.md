# MergeQuest

MergeQuest helps students and beginner developers find open-source GitHub
repositories where they can realistically make a first contribution.

A user enters up to three keywords (for example `python`, `machine learning`,
`cli`). MergeQuest searches GitHub for active repositories that have issues
labelled for beginners, and lists the best matches.

## Status

Early development. This table is kept in step with the code, not the plan.

| Capability | Status |
|---|---|
| GitHub repository search with beginner-friendly filters | Implemented |
| Command-line tool that prints recommendations | Implemented |
| Scoring and ranking with reasons shown | Not started |
| Listing specific beginner-friendly issues | Not started |
| Web page and browser extension | Not started |
| Semantic (meaning-based) matching | Not started |

## Requirements

- Python 3.10 or newer
- No third-party packages yet

## Setup

```bash
git clone https://github.com/aisutd/mergequest.git
cd mergequest
git checkout David
```

## Usage

Run these from the project folder:

```bash
python -m mergequest python "machine learning" cli
python -m mergequest "game engine" --language rust --count 3
```

- Give 1 to 3 keywords. Put quotes around a keyword that has spaces.
- `--language` keeps only repositories in that programming language.
- `--count` sets how many to show (default 5).

On some computers the command is `python3` instead of `python`.

### What counts as "beginner-friendly"

A repository is only shown if it:

- has at least one open issue labelled `good first issue`,
- has more than 50 stars,
- had a code change in the last year, and
- is not archived.

MergeQuest first looks for repositories matching all your keywords. If
there are not enough, it fills the list with repositories matching any one
of them, so later entries can be less relevant. Ranking is planned.

### Optional: GitHub token

MergeQuest works without a token, but GitHub then allows only about 10
searches per minute. To raise the limit, copy `.env.example` to `.env` and
paste a token after `GITHUB_TOKEN=`. Never commit `.env`; it is listed in
`.gitignore`.

## Running the tests

```bash
python -m unittest discover -v
```

## Project layout

```
mergequest/          Application package
  __main__.py        Lets `python -m mergequest` work
  cli.py             Reads the command you typed and prints the results
  recommend.py       Chooses which repositories to recommend
  github_client.py   The only code that talks to GitHub
  config.py          Reads the GitHub token from the environment or .env
tests/               Unit tests, one file per module
ARCHITECTURE.md      How the system is designed and what is built so far
```

`docker-compose.yml` is a placeholder from the initial project setup and is
not used by the application.

## Documentation

See [ARCHITECTURE.md](ARCHITECTURE.md) for the design, data flow, and roadmap.
