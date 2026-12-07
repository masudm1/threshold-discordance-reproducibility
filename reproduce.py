"""Reproduce the reported numerical results and figures from their seeds."""
import csv
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT/'results'
TABLES = {
    'benchmark_summary.csv': ('benchmark', 96),
    'moment_validation.csv': ('thresholds', 1478),
    'witness_confidence_sets.csv': ('thresholds', 480),
    'uniform_band_checks.csv': ('thresholds', 8160),
    'fixed_moment_set_checks.csv': ('thresholds', 117),
    'nonattainment_sequence.csv': ('thresholds', 15),
    'population_threshold_curves.csv': ('thresholds', 591),
}


def compare_table(expected, actual, count):
    with expected.open(newline='') as old, actual.open(newline='') as new:
        left, right = csv.DictReader(old), csv.DictReader(new)
        if left.fieldnames != right.fieldnames:
            raise ValueError(f'Columns differ in {actual.name}')
        rows = 0
        for rows, (reference, result) in enumerate(zip(left, right, strict=True), 1):
            for key in reference:
                if reference[key] == result[key]:
                    continue
                try:
                    a, b = float(reference[key]), float(result[key])
                except ValueError:
                    a, b = math.nan, math.nan
                if not math.isclose(a, b, rel_tol=0, abs_tol=1e-8):
                    raise ValueError(f'{actual.name}, row {rows}, {key}: '
                                     f'{reference[key]} != {result[key]}')
        if rows != count:
            raise ValueError(f'Expected {count} rows in {actual.name}, found {rows}')
    print(f'{actual.name}: matched {rows} rows', flush=True)


def unpack_original_study():
    with ZipFile(ROOT / 'original-study.zip') as archive:
        for member in archive.namelist():
            relative = Path(member)
            if relative.is_absolute() or len(relative.parts) != 2 or '..' in relative.parts:
                raise ValueError(f'Invalid original-study archive path: {member}')
            folder, _ = relative.parts
            required_suffix = {'src': '.py', 'scripts': '.py', 'tests': '.py', 'reference': '.csv'}
            if relative.suffix != required_suffix.get(folder):
                raise ValueError(f'Unexpected original-study archive member: {member}')
            destination = ROOT / relative
            if not destination.exists():
                archive.extract(member, path=ROOT)


def main():
    unpack_original_study()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', MPLBACKEND='Agg',
               DISCORDANCE_THRESHOLD_OUTPUT=str(RESULTS/'thresholds'))

    def run(*args):
        subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True)

    run('-m', 'unittest', 'discover', '-s', 'tests')
    run('-m', 'src.run_benchmark')
    run('-m', 'scripts.check_benchmark')
    run('-m', 'src.run_thresholds')
    run('-m', 'scripts.check_thresholds')
    run('-m', 'scripts.check_manuscript_examples')

    figure_inputs = RESULTS/'figure_inputs'
    figure_inputs.mkdir(exist_ok=True)
    for name, (folder, count) in TABLES.items():
        actual = RESULTS/folder/name
        compare_table(ROOT/'reference'/name, actual, count)
        shutil.copyfile(actual, figure_inputs/name)

    run('-m', 'scripts.generate_figures', '--data', str(figure_inputs))
    figures = RESULTS/'figures'
    if len(list(figures.glob('fig*.pdf'))) != 5 or len(list(figures.glob('fig*.png'))) != 5:
        raise RuntimeError('Expected five figures in both PDF and PNG formats.')
    summary = json.loads((RESULTS/'thresholds'/'validation_summary.json').read_text())
    if (summary['joint_sets_containing_truth'] != 480 or summary['band_overcoverage_failures']
            or summary['max_lp_gap'] > 1e-6 or summary['status'] != 'passed'):
        raise RuntimeError('Threshold validation failed.')
    print('Reproduction passed. See results/ for tables, certificates and figures.')


if __name__ == '__main__':
    main()
