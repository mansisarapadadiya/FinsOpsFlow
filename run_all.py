"""Run the whole Week 1 + Week 2 pipeline with one command."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from pipeline.audit import run as audit
from pipeline.generate_raw import generate
from pipeline.ingest import ingest
from pipeline.normalize_focus import normalize

ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=10_000_000, help="total rows (60%% AWS, 40%% Azure)")
    total = p.parse_args().rows
    data = ROOT / "data"
    aws_rows = total * 6 // 10

    generate(data / "raw", aws_rows, total - aws_rows)
    ingest(data / "raw", data / "parquet")
    normalize(data / "parquet", data / "finops.duckdb")

    dbt = [sys.executable, "-m", "dbt.cli.main", "build", "--project-dir", ".", "--profiles-dir", "."]
    env = {**os.environ, "FINOPS_DB": str(data / "finops.duckdb")}
    subprocess.run(dbt, cwd=ROOT / "dbt_finops", env=env, check=True)

    sys.exit(0 if audit(data / "finops.duckdb") else 1)
