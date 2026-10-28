"""Extract job skills with Claude and append the result to a JSON file."""

import argparse
import json
import os
import re
import sys
import anthropic
from pathlib import Path


DEFAULT_MODEL = "claude-haiku-5-5"
DEFAULT_OUTPUT = Path(__file__).with_name("jobskills.json")


def extract_json(text):
    """Decode a JSON object, allowing a model response wrapped in a code fence."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", text, flags=re.IGNORECASE)

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("Claude's response did not contain a JSON object.")
    return json.loads(text[start : end + 1])


def validate_extraction(data):
    if not isinstance(data, dict):
        raise ValueError("Claude's response must be a JSON object.")

    title = data.get("title")
    company = data.get("company")
    skills = data.get("expected_skills")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Claude's response is missing a job title.")
    if not isinstance(company, str):
        raise ValueError("Claude's response must include company as a string.")
    if not isinstance(skills, list) or not skills:
        raise ValueError("Claude's response must include at least one expected skill.")

    for index, skill in enumerate(skills):
        if not isinstance(skill, dict):
            raise ValueError(f"Skill {index + 1} must be a JSON object.")
        skill_id = skill.get("skill_id")
        importance = skill.get("importance")
        if not isinstance(skill_id, str) or not re.fullmatch(
            r"[a-z0-9]+(?:_[a-z0-9]+)*", skill_id
        ):
            raise ValueError(
                f"Skill {index + 1} skill_id must use lowercase snake_case."
            )
        if importance not in ("required", "preferred"):
            raise ValueError(
                f"Skill {index + 1} importance must be 'required' or 'preferred'."
            )

    return {
        "title": title.strip(),
        "company": company.strip(),
        "expected_skills": [
            {"skill_id": skill["skill_id"], "importance": skill["importance"]}
            for skill in skills
        ],
    }



def extract_skills(description, model):
    prompt = (
        "Extract the job information and skills from the job description below. "
        "Return only one JSON object with exactly these fields: "
        '{"title": string, "company": string, "expected_skills": '
        '[{"skill_id": string, "importance": "required" | "preferred"}]}. '
        "Use an empty string for company if it is not stated. Make each skill_id "
        "a concise lowercase snake_case name. Mark a skill required only when "
        "the description presents it as a requirement; use preferred for "
        "preferred, bonus, or otherwise non-required skills. Do not invent skills. "
        "Do not include skills unrelated to this position.\n\n"
        "JOB DESCRIPTION:\n"
        f"{description}"
    )

    client = anthropic.Anthropic()

    response = client.messages.create(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    text = "".join(
        block.text
        for block in response.content
        if block.type == "text"
    )

    if not text:
        raise ValueError("Claude returned an empty response.")

    return validate_extraction(extract_json(text))



def next_job_id(jobs):
    highest_id = 0
    for job in jobs:
        match = re.fullmatch(r"job_(\d+)", str(job.get("job_id", "")))
        if match:
            highest_id = max(highest_id, int(match.group(1)))
    return f"job_{highest_id + 1:03d}"


def append_job(output_path, job):
    if output_path.exists():
        with output_path.open(encoding="utf-8") as file:
            jobs = json.load(file)
        if not isinstance(jobs, list):
            raise ValueError(f"{output_path} must contain a JSON array.")
        if any(not isinstance(job, dict) for job in jobs):
            raise ValueError(f"Every entry in {output_path} must be a JSON object.")
    else:
        jobs = []

    job["job_id"] = next_job_id(jobs)
    jobs.append(job)
    with output_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(jobs, file, indent=2, ensure_ascii=False)
        file.write("\n")
    return job["job_id"]


def read_description(input_file):
    if input_file:
        description = input_file.read_text(encoding="utf-8")
    else:
        print(
            "Paste the job description below. When finished, press Ctrl+Z, "
            "then Enter:",
            file=sys.stderr,
        )
        description = sys.stdin.read()

    if not description.strip():
        raise ValueError("The job description is empty.")
    return description.strip()


def main():
    parser = argparse.ArgumentParser(
        description="Extract skills from a job description into jobskills.json."
    )
    parser.add_argument(
        "--input-file",
        type=Path,
        help="Read the job description from a UTF-8 text file instead of the terminal.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"JSON file to append the job to (default: {DEFAULT_OUTPUT}).",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL),
        help ="Claude model name.",
    )

    if not os.environ.get("ANTHROPIC_API_KEY"):
    parser.error("Set the ANTHROPIC_API_KEY environment variable first.")

    try:
        description = read_description(args.input_file)
        extracted = extract_skills(description, args.model)
        job = {
            "title": extracted["title"],
            "company": extracted["company"],
            "description": description,
            "expected_skills": extracted["expected_skills"],
        }
        job_id = append_job(args.output, job)
    except (OSError, json.JSONDecodeError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"Added {job_id} to {args.output}. Review the extracted skills before use.")


if __name__ == "__main__":
    main()