# Traj-PE v2

Code, frozen plan, model-written priors and results for the manuscript "Is the Language Model Doing the Work? A Frozen-Protocol Test of LLM-Seeded Private Evolution for Trajectory Data" (H. AbuSharkh, A. Alazzam, A. Omari, G. Malkawi, L. Al lbaisi; submitted to Applied Sciences, MDPI).

Pre-registered, held-out evaluation of Traj-PE (LLM-seeded Private Evolution for trajectories).

- `PREREGISTRATION.md` — the analysis plan, frozen at tag `prereg-v1` before any held-out run.
- `DEVIATIONS.md` — every later change, dated.
- `prior_scripts/v2_priors.py` — the logged script that wrote the model priors (run on the author's laptop; keys come from environment variables only).
- `priors/` — the priors and the full request log.
- `scripts/` — data checks and preparation.
- `src/` — the method, baselines and metrics.
- `guide/` — how to redo everything by hand, and a plain-language explanation.

Data are not redistributed. GeoLife 1.3 (Microsoft Research licence, non-commercial use), Gowalla and Brightkite (SNAP) must be downloaded from their providers.
