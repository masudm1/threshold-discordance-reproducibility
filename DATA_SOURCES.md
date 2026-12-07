# Data sources

The validation archive contains prepared inputs and recorded result tables. The original third-party files are available from their providers. Extract the archive before running the source-preparation commands below. The generated results describe the recorded pairs and the specified simulation settings.

## Camera and humidity datasets

- CRVD summaries use one green site per Bayer tile, frames 1 and 7, and noisy repeats 0 and 1. Scene numbers 1–6 are the calibration split and 7–11 the held-out split. The normalized cutoff for a fraction f above black is (240 + f × (4095 − 240)) / 4095. The supplied block summaries are derived from the release by Huanjing Yue, Cong Cao, Lei Liao, Ronghe Chu and Jingyu Yang, Intelligent Imaging and Reconstruction Laboratory, Tianjin University. The derived CRVD tables follow [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). To regenerate from the [official release](https://github.com/cao-cong/RViDeNet#dataset), remove the supplied CRVD CSVs from a working copy and run `python code/fetch_crvd.py`. The script reads the required TIFF members from the public scene archives.
- Herstal source by Claudia Falzone, [v1 on Zenodo](https://doi.org/10.5281/zenodo.13837682), CC BY 4.0. Download ECT02_c.csv, ECT02_v.csv, ECT07_c.csv, ECT07_v.csv, ISSEP_c.csv and ISSEP_v.csv into a folder called raw_herstal. Run `python data/prepare_herstal_rh.py raw_herstal --output data`. The script checks the six release checksums.
- The [US EPA Phoenix source](https://doi.org/10.23719/1531904) provides three PurpleAir series and a colocated meteorological series. Run `python data/prepare_phoenix_rh.py --output data` to read the four source files. If access to the EPA site requires manual downloading, place PA01_durango_pm25pm10.csv, PA03_durango_pm25pm10.csv, PA05_durango_pm25pm10.csv and ref-met_durango_may.csv together and pass that folder with `--inputs`.

## French presidential election, 2002

The [French Ministry of the Interior release](https://www.data.gouv.fr/datasets/election-presidentielle-2002-resultats-par-bureaux-de-vote) provides the station-level returns under the Etalab Open Licence. The supplied paired file covers 36,671 municipalities with valid votes in both rounds. Codes ZA–ZD mark the four overseas departments in this release. The table uses the municipalities and departments represented by the source, which has a narrower scope than the national count. Paris is one municipality. The [official proclamation](https://www.elysee.fr/la-presidence/proclamation-des-resultats-du-scrutin-du-8-mai-200) documents the two whole-municipality annulments. The scripts use integer ballot counts before taking shares.

Download [PR02_BVot_T1T2.txt](https://www.data.gouv.fr/api/1/datasets/r/17fbaf03-33f2-48d6-95e8-aaa13809e432) to recreate the paired file. With the source in the working directory, run:

```sh
python code/prepare_election.py PR02_BVot_T1T2.txt
python code/analyze_election.py
python code/check_election.py
```

The source checksum is pinned in the preparation script. The analysis uses exact rational moments at 50%, with an exact rational bracket for the four-summary optimum. It also reports nearby cutoffs, a minimum vote count, vote-weighted municipalities, and departments as sensitivity checks. The original election text file is available from the Ministry link above.
