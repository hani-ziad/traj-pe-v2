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

## 4. Prepare the five datasets (plan section 3)
`python3 -I scripts/prep_data.py data/raw data/` writes `beijing.pkl`, `stockholm.pkl`, `austin.pkl`, `sf.pkl`, `la.pkl`
(trajectories in km from the box centre with local hours, person ids, and the fixed 50/50 person split).
Sizes we got: Stockholm 8,206 people / 71,984 days; Austin 6,301 / 66,929; SF 1,774 / 14,062; LA 1,618 / 15,323; Beijing 177 / 9,867.

## 5. Check the code before touching held-out results
1. `python3 src/test_privacy.py` must print ALL TESTS PASSED.
2. `python3 scripts/equivalence_v1.py` (needs the v1 repository and data) must print PASS=True.

## 6. Baselines (plan section 6)
Install the third-party code (PrivTrace, AdaTrace, LDPTrace) as described in `src/baselines.py`, copy
`baselines/privtrace_run_v2.py` into the PrivTrace folder as `run_v2.py` and `baselines/ldptrace_run_seeded.py` into
LDPTrace's `code/` as `run_seeded.py`. Then, in two terminals (never two PrivTrace jobs at once):
`python3 scripts/run_baselines.py pt 1 0.5 2 4` and `python3 scripts/run_baselines.py other 1 0.5 2 4`.

## 7. Traj-PE
Copy the prior files into `priors/`. `python3 scripts/run_trajpe.py primary 1 0.5 2 4` is the confirmatory arm.
Secondary arms: `fam:<claude|gemini|deepseek>:<1|2|3>`, `hidden:<family>`, `swap`, `prioronly`, `floor`.

## 8. Confirmatory analysis
`python3 scripts/analyze_primary.py` prints the 10 tests, Holm-adjusted p-values and whether H1 and H2 are supported.

## 9. Leakage checks
`python3 scripts/memorisation.py` (pre-registered) and `python3 scripts/memorisation_seq.py` (exploratory follow-up).
Audit: `python3 scripts/audit.py 3000 1 0` and `python3 scripts/audit.py 3000 1 1` (two terminals, about 1 hour each), then `python3 scripts/audit.py merge 1`. Result: lower bound 0.01 for a claimed ε of 1.

## 10. Tables and paper
1. `python3 scripts/summarize.py` writes `results/summary.md` and `results/summary.json` (all tables, secondary Holm family).
2. The paper is in `paper/`: `body.tex` (text), `app_*.tex` (appendices), `refs.tex`, `template_v2.tex` (MDPI wrapper; needs the MDPI `Definitions/` folder, as in the Overleaf project "Traj-PE v2 (pre-registered, ISPRS IJGI)"). For a quick local preview without the MDPI class: `pdflatex main_local.tex` twice.
3. Overleaf sync: the files are pasted into the Overleaf project of the same names; `template.tex` there holds `template_v2.tex`.

## 11. Analyses added after the first review round (exploratory)
- `python3 scripts/run_trajpe.py prioronly:<prior>` and `prioronly_raw:<prior>` (prior alone), `nodata:<prior> 1 2` (random days), `forceT1 1 2` (one round), `split1`..`split5 1` with `python3 scripts/run_baselines.py splitK 1`; then `python3 scripts/analyze_splits.py`.
- Worst-case audit and positive controls: `python3 scripts/audit_worst.py 4000 ok 0` / `... 1`, the same with `2000 bug` and `2000 bug10`, then `merge ok|bug|bug10`. Results: 0.08 (ok), 0.26 (noise halved), 3.56 (noise / 10).
- Maps: `python3 scripts/make_maps.py`; appendix tables: `python3 scripts/make_appendix_tables.py`.
- GitHub's server log that dates the frozen plan: `results/github_activity_log.json`, `results/github_releases.json`.

## 12. Analyses added after the second review round (exploratory)
- `python3 scripts/run_trajpe.py prioronly:hiddenshift:claude` (and `gemini`, `uniform`), `prior:hiddenshift:claude 1` (and `gemini`, `uniform`), `puredp 1`.
- `AUDIT_N=800 python3 scripts/audit_worst.py 4000 ok 0` / `... 1`, then `AUDIT_N=800 python3 scripts/audit_worst.py merge ok` (0.18).
- `pip install global-land-mask`, then `python3 scripts/geo_validity.py`.
- `python3 scripts/summarize.py && python3 scripts/make_results_table.py && python3 scripts/make_appendix_tables.py` rebuild every table.

## 13. Analyses added after revision 2 (exploratory)
- `python3 scripts/run_baselines.py deep 1 0.5 2 4` (DP-VAE needs `pip install torch opacus`; DPTraj-PM needs v1's build in `/home/claude/trajpe/ext/dptraj_build`).
- `python3 scripts/run_trajpe.py landaware 1`, then `python3 scripts/geo_validity_land.py`.
- `python3 scripts/audit_lr.py 20000 ok 0` and `... 1` (about an hour each), then `python3 scripts/audit_lr.py merge ok`.
- Rebuild tables as in step 12.

## 14. DP-VAE diagnostic (exploratory)
- `python3 scripts/dpvae_diagnostic.py` (about 3 minutes) writes `results/dpvae_diagnostic.json`.

## 15. Figures and settings appendix
- `python3 scripts/make_figs_tikz.py` writes `paper/fig_source.tex` and `paper/fig_eps.tex` from `results/summary.json`; `python3 scripts/make_maps_tikz.py` writes the maps. `paper/app_settings.tex` is written by hand.

## 16. Prior-informed baseline (exploratory)
- `python3 scripts/run_prior_mix.py` (about 15 minutes; never together with another PrivTrace job) writes `results/prior_mix.json`; `scripts/make_results_table.py` adds its rows to the appendix table.

## 17. Corrected DP Markov baseline
- `python3 scripts/run_baselines.py markovfix 1 0.5 2 4` (5 minutes) writes `results/baselines_markovfix.json`; `scripts/summarize.py` uses these runs and keeps the old ones under the name `DPMarkov_v1_undernoised` (not shown in the paper).

## 18. Submission package (MDPI Applied Sciences)
- Overleaf project "Traj-PE v2 (Applied Sciences)": `paper/template_v2.tex` is uploaded as `template.tex`; the other `paper/*.tex` files keep their names. Recompile, then download the PDF and Menu → Download → Source (.zip).
- Supplementary S1: `git archive --format=zip --prefix=S1_traj-pe-v2/ -o S1.zip HEAD -- . ':(exclude)paper/REVIEWS_v2.md' ':(exclude)paper/REVIEW_INPUT_v2.txt' ':(exclude)paper/main_local.tex'`.
- Supplementary S2: the same `git archive` on the v1 repo, excluding `paper/` and review files.
- Before sharing either zip, grep it for the prefixes of the API keys you used (kept outside this repository); nothing may match.
- Submit at susy.mdpi.com, section Computing and Artificial Intelligence; cover letter, reviewers and checklist are in the Claude Doc "Applied Sciences submission: cover letter and checklist".
