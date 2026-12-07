"""Replay empirical analyses and supplemental simulations from prepared data."""

import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from reproduce import compare_table

ROOT = Path(__file__).resolve().parent
SCRIPTS = (
    "analyze_real",
    "field_moment_brackets",
    "simulate",
    "check_validation",
    "analyze_election",
    "check_election",
)


def extract_bundle(work):
    with ZipFile(ROOT / "validation.zip") as bundle:
        for name in bundle.namelist():
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or "\\" in name:
                raise ValueError(f"Invalid archive path {name!r}")
        bundle.extractall(work)
    for line in (work / "SHA256SUMS.txt").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        if hashlib.sha256((work / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Invalid checksum for {name}")


def main():
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1")
    with TemporaryDirectory(prefix="discordance-validation-") as directory:
        work = Path(directory)
        extract_bundle(work)
        reference = work / "reference"
        results = work / "results"
        results.rename(reference)
        results.mkdir()

        for script in SCRIPTS:
            subprocess.run([sys.executable, f"code/{script}.py"],
                           cwd=work, env=env, check=True)

        expected_tables = sorted(reference.glob("*.csv"))
        if not expected_tables or set(results.glob("*.csv")) != {
            results / expected.name for expected in expected_tables
        }:
            raise ValueError("Regenerated tables differ from the archived table list")
        for expected in expected_tables:
            with expected.open(newline="") as reference_file:
                row_count = sum(1 for _ in reference_file) - 1
            compare_table(expected, results / expected.name, row_count)

        destination = ROOT / "results" / "validation"
        shutil.copytree(results, destination, dirs_exist_ok=True)
        print(f"Validation passed. Recreated {len(expected_tables)} tables in {destination}.")


if __name__ == "__main__":
    main()
