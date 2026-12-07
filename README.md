# Threshold discordance from paired measurements

Code, prepared data, and reference results for **How often do paired measurements fall on opposite sides of a threshold? A sharp bound from two moments**.

## Reproduce the analyses

| Analysis | Command | Outputs |
|---|---|---|
| Original synthetic study and figures | `python reproduce.py` | `results/` |
| Empirical validation and additional simulations | `python reproduce_validation.py` | `results/validation/` |

Use Python 3.12 in a virtual environment and install the pinned dependencies.

```sh
python -m pip install -r requirements.txt
```

The validation uses public CRVD camera data, Herstal and Phoenix relative
humidity data, and official 2002 French presidential election returns. See
[DATA_SOURCES.md](DATA_SOURCES.md) for provenance, input filenames, and commands
to regenerate the processed data. Both workflows run offline after installation
using the supplied data and reference tables.

## Empirical validation and additional simulations

[validation.zip](validation.zip) contains Python analysis scripts under
`code/`, processed inputs under `data/`, reference CSVs under `results/`,
and checksums. The runner validates input checksums before replaying the
analyses in a temporary directory. It checks the regenerated tables against
the reference CSVs, allowing small numerical variation, and saves the new
tables in `results/validation/`.

| Analysis | Reference tables in the archive |
|---|---|
| CRVD held-out agreement, recovery, and sensitivity | `crvd_summary.csv`, `crvd_by_test_scene.csv`, `crvd_margin_grid.csv`, `crvd_calibration_sensitivity.csv`, `crvd_stratified_moments.csv` |
| Herstal and Phoenix calibration, flags, and bounds | `humidity_calibration.csv`, `humidity_flags.csv`, `humidity_reference_moments.csv`, `humidity_moment_brackets.csv`, `humidity_reference_sensitivity.csv` |
| French election crossing bounds and cutoff sensitivity | `france_2002_crossing_bounds.csv`, `france_2002_cutoff_sensitivity.csv` |
| Simulation methods, coverage, and population benchmarks | `simulation_summary.csv`, `simulation_population_moments.csv` |

The additional simulations use seed **202612071** with **400 replicates**
in each of **51 settings**. They compare moment bounds and paired-reading
rules under bounded noise, Gaussian noise, correlated errors with bias,
and a change in error behavior after calibration. The election cutoff
table reuses the same pair of summaries at 40%, 50%, and 60%.

## Original synthetic study

[original-study.zip](original-study.zip) contains the simulation source, tests, figure scripts, and seven frozen reference tables. The runner unpacks any missing inputs before executing the original workflow. To inspect all the inputs or run individual modules directly, unpack the archive first.

~~~sh
python -m zipfile -e original-study.zip .
~~~

Use Python 3.12 in a virtual environment. From the repository root, run:

```text
python -m pip install -r requirements.txt
python reproduce.py
```

The full run takes roughly one to three minutes on a recent Linux machine. It generates the observations from seeds **20261071** and **20261081**, checks the numerical certificates, compares seven result tables with the archived tables, and makes five figures. A failed check stops the run with a nonzero exit status. This run uses simulated observations and needs no external datasets.

| Location | Contents |
|---|---|
| `src/` | Sharp bound, extremal laws, noisy-measurement scores, and simulation programs |
| `scripts/` | Independent numerical checks, exact marginal-mean examples, and plotting |
| `reference/` | Frozen result tables for comparison |
| `results/` | Generated culture scores, tables, optimization certificates, and figures |

For figures alone, run `python -m scripts.generate_figures` after installing the dependencies. This draws the same results from the archived tables. The full run draws them from the regenerated tables.

| Figure | Main inputs |
|---|---|
| 1. Moment geometry | Analytic boundary and `population_threshold_curves.csv` |
| 2. Extremal laws | Two-point example and `nonattainment_sequence.csv` |
| 3. Noise benchmark | `benchmark_summary.csv` |
| 4. Confidence bands | `uniform_band_checks.csv` |
| 5. Validation | `moment_validation.csv`, `fixed_moment_set_checks.csv`, and `population_threshold_curves.csv` |

The expected run contains **9,600 simulated datasets**, **28,800 method evaluations**, **1,478 population optimization problems**, and **8,277 confidence-set optimization problems**. Confidence-set checks use 480 analyses of 360 simulated datasets. The comparison that adds both marginal means uses exact population examples. The numerical certificates use floating-point tolerances. Plot metadata and rendering may vary across systems.
