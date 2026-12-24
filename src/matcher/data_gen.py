"""Generate a reproducible synthetic resume matching dataset."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SEED = 42
REFERENCE_TIME = datetime(2025, 1, 1, tzinfo=timezone.utc)
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai", "Kolkata", "Remote"]
SKILLS = ["Python", "SQL", "Machine Learning", "FastAPI", "Docker", "AWS", "React", "Node.js", "Java", "Git", "Pandas", "PostgreSQL", "Kubernetes", "TypeScript", "scikit-learn"]
ALIASES = {"Node.js": ["Node.js", "NodeJS", "nodejs "], "Python": ["Python", "python ", "PYTHON"], "SQL": ["SQL", "sql ", "Sql"]}
ROLES = ["Data Analyst", "Machine Learning Engineer", "Backend Engineer", "Full Stack Developer", "Data Scientist", "Platform Engineer", "AI Engineer", "Software Engineer"]


def _timestamp(rng: random.Random) -> str:
    offset = rng.randint(0, 182 * 24 * 60 * 60)
    return (REFERENCE_TIME - timedelta(seconds=offset)).isoformat().replace("+00:00", "Z")


def generate_dataset(seed: int = SEED) -> dict[str, list[dict[str, Any]]]:
    """Return candidates, jobs, and outcomes using only deterministic local randomness."""
    rng = random.Random(seed)
    candidates = []
    for index in range(1, 301):
        fresh_grad = rng.random() < 0.2
        years_exp = round(rng.uniform(0, 1.5) if fresh_grad else rng.uniform(1, 15), 1)
        count = rng.randint(1, 4) if fresh_grad else rng.randint(3, 8)
        skills = rng.sample(SKILLS, count)
        raw_skills = [rng.choice(ALIASES.get(skill, [skill])) for skill in skills]
        city = rng.choice(CITIES)
        resume_text = f"{rng.choice(['Recent graduate', 'Experienced professional', 'Career changer'])} based in {city}. Skills include {', '.join(raw_skills)}."
        candidates.append({"candidate_id": f"cand_{index:04d}", "city": city, "years_exp": years_exp, "raw_skills": raw_skills, "resume_text": resume_text})

    jobs = []
    for index in range(1, 61):
        required = rng.sample(SKILLS, rng.randint(2, 4))
        preferred = rng.sample([skill for skill in SKILLS if skill not in required], rng.randint(1, 3))
        jobs.append({"job_id": f"job_{index:03d}", "title": rng.choice(ROLES), "required_skills": required, "preferred_skills": preferred, "created_at": _timestamp(rng)})

    pairs = rng.sample([(c["candidate_id"], j["job_id"]) for c in candidates for j in jobs], 1200)
    outcomes = []
    for candidate_id, job_id in pairs:
        outcomes.append({"candidate_id": candidate_id, "job_id": job_id, "applied_at": _timestamp(rng), "shortlisted": int(rng.random() < 0.28)})
    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_jsonl(dataset: dict[str, list[dict[str, Any]]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, records in dataset.items():
        path = output_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            for record in records:
                stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output-dir", type=Path, default=Path("data/synthetic"))
    args = parser.parse_args()
    dataset = generate_dataset(args.seed)
    write_jsonl(dataset, args.output_dir)
    print(f"Wrote {sum(map(len, dataset.values()))} records to {args.output_dir}")


if __name__ == "__main__":
    main()
