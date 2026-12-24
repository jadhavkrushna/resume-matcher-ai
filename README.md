# Resume Matcher AI

A CPU friendly Python scaffold for a resume matching project. Week 1 provides a reproducible, fictional dataset generator; later packages are ready for taxonomy, ranking, safety, and API work. No paid API keys or external services are needed.

## Features

- Exactly 300 synthetic candidates, 60 fictional job postings, and 1,200 application outcomes.
- Seeded local randomness, a fixed UTC reference date, deterministic ordering, and stable UTF-8 JSONL serialization.
- Deliberately varied skill casing, whitespace, aliases, experience, and sparse graduate profiles.
- A `src`-layout package installable with pip.

## Repository structure

```text
src/matcher/       Generator and future taxonomy, ranking, safety, and API packages
tests/              Dataset validation and reproducibility tests
data/synthetic/     Generated JSONL datasets
pyproject.toml      src-layout package configuration
requirements.txt    Pinned runtime and test dependencies
```

## Setup and run (three steps)

1. Install Python 3.10 or newer. From PowerShell, create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install the pinned dependencies and this project in editable mode:
   ```powershell
   python -m pip install -r requirements.txt
   python -m pip install -e .
   ```
3. Generate the dataset and run tests:
   ```powershell
   python -m matcher.data_gen --seed 42
   python -m pytest
   ```

Generation writes `data/synthetic/candidates.jsonl`, `jobs.jsonl`, and `applications.jsonl`. Pass `--output-dir PATH` to use another directory. Output directories are created as needed.

The generator uses an isolated `random.Random(seed)`, so it does not depend on or alter global random state. It uses a fixed reference date of 2025-01-01 UTC, selects timestamps in the preceding 182 days, and sorts records by stable IDs before writing. JSON keys are sorted, separators are fixed, and UTF-8 files use LF newlines. Repeated runs with the same seed therefore produce byte-identical files; a different seed changes the generated content.

All records are fictional and generated locally. `.env.example` contains placeholders only; no credentials are used.
