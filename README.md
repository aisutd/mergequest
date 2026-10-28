# MergeQuest

## Description

MergeQuest helps students and beginner developers find and understand their first open-source contributions. It matches users with healthy, newcomer-friendly repositories and issues, explains codebases in accessible language, and uses code retrieval to connect issues with relevant implementation details.

## Planned Technologies

- Python, JavaScript, and SQL
- React, Next.js, and Tailwind CSS
- FastAPI, PostgreSQL, and ChromaDB
- Sentence Transformers, LangChain, scikit-learn, and Claude API

## Turning a Job Description into JSON

`ingestion.py` uses the Claude API to extract a job title, company, and
required/preferred skills. It appends the result to `jobskills.json` in the
existing format. Python's standard library is used; no package installation is
needed.

In PowerShell, set your Anthropic API key and a Claude model available to your
account:

```powershell
$env:ANTHROPIC_API_KEY = "your-api-key"
$env:ANTHROPIC_MODEL = "your-claude-model"
```

Run the script and paste the job description. When finished, press `Ctrl+Z`,
then `Enter`:

```powershell
python ingestion.py
```

You can also save the description in a UTF-8 text file and run:

```powershell
python ingestion.py --input-file .\job-description.txt
```

The script appends one job to `jobskills.json` and prints the assigned job ID.
Review the extracted skills for accuracy. To save to a different JSON file,
pass `--output .\another-file.json`.

## Docker Setup

Make sure Docker Desktop is installed and running.

```bash
docker compose up -d
docker compose down
docker compose ps
```

This is a generic starter configuration. The team can add project-specific dependencies and startup commands later.
