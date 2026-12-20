# How to redo Traj-PE v2 by hand

## 1. Data
1. GeoLife 1.3: https://www.microsoft.com/en-us/download/details.aspx?id=52367 → `Geolife Trajectories 1.3.zip` (non-commercial licence).
2. Gowalla check-ins: https://snap.stanford.edu/data/loc-gowalla_totalCheckins.txt.gz
3. Brightkite check-ins: https://snap.stanford.edu/data/loc-brightkite_totalCheckins.txt.gz
Put the three files, unchanged, in one folder (`data/raw/`).

## 2. City choice (already done, recorded in the plan)
`python3 scripts/metro_counts.py data/raw/loc-gowalla_totalCheckins.txt.gz` (and the same for Brightkite) prints distinct users per 0.5° cell. Take the top two cells per provider, skipping New York and Tokyo.

## 3. Model priors (needs API keys; costs about $5)
1. Set keys in the terminal only: `set TRAJPE_GEMINI=...`, `set TRAJPE_DEEPSEEK=...`, optionally `set TRAJPE_KEY=...` (Claude). Never paste keys into files or chats.
2. `python prior_scripts/v2_priors.py` in an empty folder. It writes `prior_<family>_<city>_<variant>_rep<r>.txt` and `run_log_v2.jsonl`; rerun it until it says Done.

## 4. Next steps
Data preparation, the method, baselines and the analysis are added below as they are built, each with the exact command.
