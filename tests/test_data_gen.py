from matcher.data_gen import generate_dataset, write_jsonl


def test_seeded_dataset_is_identical(tmp_path):
    first = generate_dataset(42)
    second = generate_dataset(42)
    assert first == second
    assert len(first["candidates"]) == 300
    assert len(first["jobs"]) == 60
    assert len(first["outcomes"]) == 1200

    left, right = tmp_path / "left", tmp_path / "right"
    write_jsonl(first, left)
    write_jsonl(second, right)
    for filename in ("candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"):
        assert (left / filename).read_bytes() == (right / filename).read_bytes()
