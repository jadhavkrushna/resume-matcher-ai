# Resume Matcher AI — Week 1 bootstrap

A small, CPU-only project scaffold with a deterministic synthetic dataset generator. No paid API keys or external services are needed.

## Setup and run

1. Create and activate a virtual environment, then install the pinned dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\\Scripts\\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Generate the three JSONL files with the default seed (42):
   ```bash
   # Windows PowerShell
   $env:PYTHONPATH="src"; python -m matcher.data_gen
   # macOS/Linux
   PYTHONPATH=src python -m matcher.data_gen
   ```
   To select another seed or output folder, add `--seed 7 --output-dir data/synthetic`.
3. Run the tests:
   ```bash
   # Windows PowerShell
   $env:PYTHONPATH="src"; pytest
   # macOS/Linux
   PYTHONPATH=src pytest
   ```

The generator creates 300 candidates, 60 jobs, and 1,200 unique candidate/job application outcomes. Timestamps fall in a fixed six-month window ending 2025-01-01 UTC. A local `random.Random` instance keeps results reproducible without changing the caller's global random state. JSONL is written with sorted keys and fixed newline handling, so identical seeds produce byte-identical files.

`.env.example` contains placeholders only. This task does not use environment variables or credentials.
