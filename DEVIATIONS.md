# Deviations from the frozen plan

Every change to `PREREGISTRATION.md` after tag `prereg-v1` is listed here, with the date, the reason and the runs it affects. An empty list means no deviation.

| Date | Section | Change | Reason | Runs affected |
|---|---|---|---|---|
| 2026-12-21 | §2 | Factual correction, not a design change: the plan says prior generation "started a few hours before this plan was committed". The request log shows it started at 20:18 UTC, eight minutes before the commit (20:26 UTC), and ended at 21:09 UTC. The prompts were fixed before the commit and contain no data. | Accuracy of the disclosure | None |

## Implementation notes (not changes to the plan)

- 2026-12-21. PrivTrace's own level-1 rule (`floor(sqrt(points/600))`) stops with "need no dividing" when a dataset has fewer than about 2,400 points (SF, LA, Beijing private halves with one day per person). The wrapper then uses the smallest split, 2 x 2. This only affects the secondary configurations "default" and "tuned"; the pre-named comparator fixes L1 = 4 and never uses the rule. PrivTrace's code is unchanged.
- 2026-12-21. PrivTrace normally takes the study area from the min/max of the private points; the wrapper gives it the public ±30 km box instead, as the plan requires for every method (section 4).
- 2026-12-21. DP-Markov is v1's code unchanged; it never writes trajectories shorter than 3 points, while v2 data keep days with 2 records. This handicaps it on the points-per-trajectory metric only.
- 2026-12-21. **DP-STTS not run.** Its public code (Etherious72/DP-STTS, driver `baselines/dpstts_driver.py`) builds a prefix tree that assumes every trajectory is sampled at every time step and moves only to neighbouring cells. On our check-in data (gaps of hours) it stops with "cannot find the node" inside `loadData2Markov3`. Making it run would mean changing the algorithm, which the plan does not allow (section 6). Reported in the paper with this reason.
- 2026-12-21. **HRNet not run.** Its public code (Emory-AIMS/priv_traj_gen) is built for a GPU inside Docker and needs a map-matched road graph from OpenStreetMap; our environment has no GPU, no Docker and cannot download OpenStreetMap data. Reported in the paper with this reason.
- 2026-12-21. A PrivTrace run that does not finish in 20 minutes is stopped and counted as a failed try (plan section 10: up to 3 tries). One Beijing run at ε = 0.5 hung in PrivTrace's own generator and succeeded on the second try.

## Exploratory analyses added after the first review round (21 Dec 2026), not part of the plan
- Every prior scored alone (`prioronly:*`, `prioronly_raw:*`), Traj-PE with random days in place of the private half (`nodata:*`), one round forced (`forceT1`), five more person splits (`split1`..`split5`, Traj-PE and the comparator), the memorisation checks on all three draws, a worst-case audit with two positive controls (`scripts/audit_worst.py`), DP-STTS on raw one-minute GeoLife traces (`scripts/beijing_raw_days.py`; it fails as before). One PrivTrace run of split 5 (Beijing) hung once and ran on the second try.

## After the second review round (21 Dec 2026), exploratory
- `prior:hiddenshift:<f>` / `prioronly:hiddenshift:<f>` (hidden prior moved 12 km off centre), `prior:uniform` / `prioronly:uniform` (no model), `puredp`, worst-case audit at 800 people (`AUDIT_N=800`), `scripts/geo_validity.py` (land/water, `global-land-mask`).
- Bug fixed: `summarize.py` had merged the extra-split comparator runs (`baselines_splitK.json`) into the frozen-split cells of the appendix tables of the second draft. The main tables and `analyze_primary.py` read the frozen-split files directly and were not affected.

## After revision 2 (21 Dec 2026), exploratory
- Two more secondary baselines, not in the plan: `deep` group in `scripts/run_baselines.py` = DP-VAE (our DP-SGD autoencoder, v1 model) and DPTraj-PM (v1 Linux port, default grid 6, cell jitter, resampled to n_out).
- `landaware` arm of `scripts/run_trajpe.py`: edits that put a point on water are redrawn (public land mask). Water shares in `scripts/geo_validity_land.py`.
- `scripts/audit_lr.py`: worst-case audit with the exact log-likelihood-ratio statistic and 20,000 runs per arm.

## Author line (21 Dec 2026)
- `PREREGISTRATION.md` is identical to the file at tag `prereg-v1` (`git diff prereg-v1 -- PREREGISTRATION.md` is empty). Its author line names Muhammad Wannous; he is not an author of the manuscript, and Lama Al lbaisi, who is, is not named in the plan. The manuscript's authors are Hani AbuSharkh, Azmi Alazzam, Asem Omari, Ghassan Malkawi and Lama Al lbaisi.

## Third review round (21 Dec 2026), exploratory
- `scripts/dpvae_diagnostic.py`: why the DP-VAE's error rises with epsilon (Stockholm, 3 seeds; spread of released points, errors against training days, non-private version).
- `scripts/run_prior_mix.py`: naive prior-informed baseline (the comparator's release mixed with prior days; shares 0.25 / 0.5 / 0.75; named primary prior and Claude's hidden-name prior).
- `paper/fig_maps_v2.tex` is now drawn with coloured rules (same data), so the paper compiles within Overleaf's time limit.
