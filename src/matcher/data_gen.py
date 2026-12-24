"""Generate a reproducible, fictional resume matching dataset."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SEED = 42
REFERENCE_TIME = datetime(2025, 1, 1, tzinfo=timezone.utc)
WINDOW_SECONDS = 182 * 24 * 60 * 60
CITIES = ("Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Remote")
SKILLS = ("Python", "Java", "JavaScript", "React", "Node.js", "SQL", "Docker", "AWS", "Machine Learning", "FastAPI", "Git", "Pandas", "PostgreSQL", "Kubernetes", "TypeScript", "scikit-learn")
ALIASES = {
    "Python": ("Python", "python", "PYTHON", "python "),
    "Node.js": ("Node.js", "NodeJS", "node js"),
    "SQL": ("SQL", "sql ", "Sql"),
    "JavaScript": ("JavaScript", "javascript", "JAVASCRIPT"),
}
ROLES = ("Data Analyst", "Machine Learning Engineer", "Backend Engineer", "Full Stack Developer", "Data Scientist", "Platform Engineer", "AI Engineer", "Software Engineer", "Frontend Developer", "Cloud Engineer")


def _timestamp(rng: random.Random) -> str:
    """Choose an ISO-8601 UTC timestamp within the fixed six-month window."""
    offset = rng.randint(0, WINDOW_SECONDS)
    return (REFERENCE_TIME - timedelta(seconds=offset)).isoformat().replace("+00:00", "Z")


def generate_dataset(seed: int = SEED) -> dict[str, list[dict[str, Any]]]:
    """Build exactly 300 candidates, 60 jobs, and 1,200 applications."""
    rng = random.Random(seed)
    candidates: list[dict[str, Any]] = []
    for index in range(1, 301):
        fresh_grad = index % 5 == 0
        years_exp = 0.0 if fresh_grad else round(rng.uniform(0.5, 15), 1)
        skill_count = rng.randint(1, 2) if index % 7 == 0 else (rng.randint(1, 4) if fresh_grad else rng.randint(3, 8))
        canonical_skills = rng.sample(SKILLS, skill_count)
        raw_skills = [rng.choice(ALIASES.get(skill, (skill,))) for skill in canonical_skills]
        city = rng.choice(CITIES)
        intro = "Recent graduate seeking an entry-level role" if fresh_grad else rng.choice(("Experienced professional", "Software engineer", "Technology specialist"))
        resume_text = f"{intro} based in {city}. Worked on fictional academic and personal projects involving {', '.join(raw_skills)}."
        candidates.append({"candidate_id": f"cand_{index:04d}", "city": city, "years_exp": years_exp, "raw_skills": raw_skills, "resume_text": resume_text})

    jobs: list[dict[str, Any]] = []
    for index in range(1, 61):
        required = rng.sample(SKILLS, rng.randint(2, 4))
        preferred = rng.sample([skill for skill in SKILLS if skill not in required], rng.randint(1, 3))
        minimum_exp = rng.choice((0, 1, 2, 3, 5))
        jobs.append({"job_id": f"job_{index:03d}", "title": rng.choice(ROLES), "required_skills": required, "preferred_skills": preferred, "min_years_exp": minimum_exp, "created_at": _timestamp(rng)})

    pairs = rng.sample([(candidate["candidate_id"], job["job_id"]) for candidate in candidates for job in jobs], 1200)
    applications = [
        {"candidate_id": candidate_id, "job_id": job_id, "applied_at": _timestamp(rng), "shortlisted": int(rng.random() < 0.28)}
        for candidate_id, job_id in pairs
    ]
    # Guarantee the full six-month boundary is represented, independent of seed.
    applications[0]["applied_at"] = REFERENCE_TIME.isoformat().replace("+00:00", "Z")
    applications[1]["applied_at"] = (REFERENCE_TIME - timedelta(seconds=WINDOW_SECONDS)).isoformat().replace("+00:00", "Z")
    applications.sort(key=lambda record: (record["candidate_id"], record["job_id"]))
    return {"candidates": candidates, "jobs": jobs, "applications": applications}


def write_jsonl(dataset: dict[str, list[dict[str, Any]]], output_dir: Path) -> None:
    """Write stable UTF-8 JSONL files, creating the output directory as needed."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for name in ("candidates", "jobs", "applications"):
        if name == "applications":
            records = sorted(dataset[name], key=lambda record: (record["candidate_id"], record["job_id"]))
        else:
            id_field = "candidate_id" if name == "candidates" else "job_id"
            records = sorted(dataset[name], key=lambda record: record[id_field])
        path = output_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            for record in records:
                stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED, help=f"random seed (default: {SEED})")
    parser.add_argument("--output-dir", type=Path, default=Path("data/synthetic"), help="directory for generated JSONL files")
    args = parser.parse_args()
    dataset = generate_dataset(args.seed)
    write_jsonl(dataset, args.output_dir)
    print(f"Wrote 300 candidates, 60 jobs, and 1,200 applications to {args.output_dir}")


if __name__ == "__main__":
    main()
