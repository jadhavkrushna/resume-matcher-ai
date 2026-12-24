from datetime import datetime

from matcher.data_gen import generate_dataset, write_jsonl


def test_dataset_counts_fields_references_and_binary_labels():
    dataset = generate_dataset(42)
    candidates, jobs, applications = dataset["candidates"], dataset["jobs"], dataset["applications"]
    assert len(candidates) == 300
    assert len(jobs) == 60
    assert len(applications) == 1200
    assert all({"candidate_id", "city", "years_exp", "raw_skills", "resume_text"} <= row.keys() for row in candidates)
    assert all({"job_id", "title", "required_skills", "preferred_skills", "created_at", "min_years_exp"} <= row.keys() for row in jobs)
    assert all({"candidate_id", "job_id", "applied_at", "shortlisted"} <= row.keys() for row in applications)
    candidate_ids = {row["candidate_id"] for row in candidates}
    job_ids = {row["job_id"] for row in jobs}
    assert all(row["candidate_id"] in candidate_ids and row["job_id"] in job_ids for row in applications)
    assert all(row["shortlisted"] in (0, 1) for row in applications)


def test_timestamps_span_six_months():
    dataset = generate_dataset(42)
    times = [datetime.fromisoformat(row["applied_at"].replace("Z", "+00:00")) for row in dataset["applications"]]
    assert (max(times) - min(times)).days >= 181


def test_independent_seeded_runs_are_byte_identical(tmp_path):
    left, right = tmp_path / "left", tmp_path / "nested" / "right"
    write_jsonl(generate_dataset(42), left)
    write_jsonl(generate_dataset(42), right)
    for filename in ("candidates.jsonl", "jobs.jsonl", "applications.jsonl"):
        assert (left / filename).read_bytes() == (right / filename).read_bytes()


def test_different_seeds_produce_different_data(tmp_path):
    left, right = tmp_path / "seed42", tmp_path / "seed43"
    write_jsonl(generate_dataset(42), left)
    write_jsonl(generate_dataset(43), right)
    assert any((left / name).read_bytes() != (right / name).read_bytes() for name in ("candidates.jsonl", "jobs.jsonl", "applications.jsonl"))
