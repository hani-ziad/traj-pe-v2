# Traj-PE v2 — Analysis plan (frozen before any held-out run)

**Frozen:** 21 December 2026 (Asia/Dubai), by commit and tag `prereg-v1` in this repository.
**Authors:** Hani Abusharkh (corresponding), Azmi Alazzam, Asem Omari, Ghassan Malkawi, Muhammad Wannous — Higher Colleges of Technology, Al Ain, UAE.
**Predecessor:** Traj-PE v1 (private repository `hani-ziad/traj-pe`, commit `59ed484`). Everything learned there is treated as *development*; nothing in this plan may be changed after the tag. Changes go to `DEVIATIONS.md` with a date and a reason, and are reported as deviations in the paper.

## 1. Question

At the same person-level privacy budget, does Traj-PE (a language model writes candidate trajectories once; people vote for their nearest candidate under Gaussian noise; candidates are edited without a model; repeat) produce synthetic trajectories that are

- **H1 (non-inferiority):** no more than 10% worse than the pre-named comparator on spatial density, and
- **H2 (superiority):** better than the pre-named comparator on trip structure (origin–destination),

on held-out datasets from data providers and cities that were never used to design, tune or debug the method?

## 2. What was known before freezing (disclosure)

- The method, its settings and all baselines' settings come from v1 (Foursquare Tokyo/New York, LYMob cities, Porto taxis). None of the v2 data were used to build them.
- On the v2 raw files we only (a) checked file integrity and (b) counted distinct users and user-days per 0.5° cell in Gowalla and Brightkite, to apply the city-selection rule in §3. No trajectory-level statistic of any v2 dataset was computed.
- The model priors (§5) were generated on 20–21 December 2026 from prompts that contain only public information (city name, a ±30 km box, data type and era). The prompts were written without looking at the v2 data. Generation started a few hours before this plan was committed; the prompts and every response are logged in `priors/run_log_v2.jsonl`.

## 3. Held-out datasets

| Key | Provider (type) | City | Box centre (public landmark), box = ±30 km | Time zone |
|---|---|---|---|---|
| beijing | GeoLife 1.3 (GPS) | Beijing | Tiananmen Square 39.9087 N, 116.3975 E | Asia/Shanghai |
| stockholm | Gowalla (check-ins) | Stockholm | Stockholm Central Station 59.3303 N, 18.0586 E | Europe/Stockholm |
| austin | Gowalla (check-ins) | Austin | Texas State Capitol 30.2747 N, 97.7404 W | America/Chicago |
| sf | Brightkite (check-ins) | San Francisco | San Francisco City Hall 37.7793 N, 122.4193 W | America/Los_Angeles |
| la | Brightkite (check-ins) | Los Angeles | Los Angeles City Hall 34.0537 N, 118.2428 W | America/Los_Angeles |

**City-selection rule (applied before freezing):** for each check-in provider, the two 0.5° cells with the most distinct users, excluding cities used in v1 (New York, Tokyo). GeoLife has one city. A city could have been picked by both providers; this did not happen.

**Units and trajectories.** The privacy unit is a **person** (user id). A trajectory is one person's records on one local calendar day inside the box. Pre-processing, fixed now:
- Check-ins: drop exact (0,0) coordinates; keep records inside the box; convert UTC to local time with the zone above; drop a record if it is at the same venue id as the previous record of that day; keep days with ≥ 2 records; keep at most the first 12 records of a day.
- GeoLife: keep points inside the box; local day in Asia/Shanghai; resample each day to the first point in every 10-minute slot; drop a point less than 200 m from the previous kept point; keep days with ≥ 2 points; keep at most 12 points per day, chosen evenly in time (first and last always kept).
- Coordinates are projected to km relative to the box centre (local equirectangular projection), as in v1.

**Train/test split (new in v2).** Persons are split 50/50 at random (seed 20261221) into a *private* half, which is the only input any method sees, and a *reference* half, against which every utility metric is computed. This removes the advantage a method gets from reproducing its own input. The split is done once and is the same for all methods.

## 4. Privacy

- Person-level (ε, δ)-DP, δ = 10⁻⁵. **Primary ε = 1.** Secondary ε ∈ {0.5, 2, 4}.
- Every method gets the same public information: the box, the time zone and the era of the data. Nothing else (no public road network or POI list) unless stated in §8 as a secondary analysis applied to every method.
- Every method must bound each person's contribution. Traj-PE gives each of a person's k_u days the weight 1/k_u. Baselines that assume one trajectory per person get **one day per person**, drawn uniformly (seed 20261221 + run). Baselines that need the dataset size get it from the same noisy count as Traj-PE (Laplace, 0.05 ε, charged to their budget) unless the method already releases its own private size.

## 5. Method under test (frozen)

Traj-PE as specified in v1 (Algorithm 1), with the three v1 add-ons that were exploratory there now **fixed in advance**:
1. Size step: n̂ = max(100, round(n + Lap(20/ε))); vote rounds use 0.95 ε.
2. Candidates m = min(2000, max(200, ⌊n̂/10⌋)); output size min(n̂, 5000); T = 5 rounds; σ = √T·σ₀ with σ₀ from the analytic Gaussian mechanism; threshold one σ, then clip at zero; edit sizes fall linearly from 3.0 to 0.8 km and from 1.5 to 0.5 h.
3. Hour calibration (all five datasets have times): 0.1 ε for a Laplace hour histogram (scale 120/ε, 12-point cut, negatives set to zero); Algorithm 1 runs with 0.9 ε.
4. Small-signal rule: if n̂/σ < 150, use one round with ⌊n̂/σ₁⌋ candidates (at least 50, at most m).

**Prior (primary):** the union of the three model families' first named prior (`rep1`) for that city — Claude Sonnet 5.5, Gemini 3.8 Flash and DeepSeek (Flash) — 200 trajectories each, 600 in total. Lines that do not parse or fall outside the box are dropped; nothing else is filtered.

**Implementation:** a clean re-implementation in `src/` of this repository. Before any held-out run it must pass (a) the v1 privacy unit tests (`test_privacy.py`, ported) and (b) an equivalence check: on v1 city B at ε = 1, 10 runs, its density and trip errors must lie within the v1 10-run range. If (b) fails, the bug is fixed on v1 data only and the fix is logged in `DEVIATIONS.md`.

## 6. Comparator and baselines

- **Pre-named comparator for H1 and H2:** PrivTrace with the fixed first-level grid L1 = 4 (the configuration that was strongest in v1).
- Other DP baselines (secondary family): PrivTrace default; PrivTrace tuned (grid 100, chosen on v1 data); AdaTrace; DP-Markov (v1 implementation). HRNet (Emory-AIMS/priv_traj_gen) and DP-STTS (Etherious72/DP-STTS) are added if their public code runs on our input within two working days each; if not, this is reported with the reason, not hidden.
- LDPTrace is a *local* DP method; it is reported in a separate table and never pooled with central-DP methods. Its seed is varied per run (v1 bug fix).
- References (not competitors): reference-half vs private-half real data (noise floor); prior alone (ε not spent, no data used); uniform random trajectories.
- Baseline settings are frozen as in v1. No baseline is tuned on v2 data.

## 7. Outcomes

**Primary (20 × 20 grid of 3 km cells over the box):**
- M1 density error: Jensen–Shannon divergence (base 2) between the visit-count histograms of the release and the reference half.
- M2 trip error: JSD between the (start cell, end cell) histograms.

**Secondary (own Holm family, two-sided):** density on 40 × 40 and on a grid shifted by half a cell; transition error (moves between different cells); range-query error (200 random rectangles, seed 20261221, relative error with sanity bound 0.1% of points); trip length, diameter, points per trajectory and hour errors (JSD, v1 bins); top-100 frequent-pattern F1; rare-cell recall; next-cell top-5 accuracy of a first-order model trained on the release and tested on the reference half.

## 8. Analysis

- **Runs:** 10 independent runs per method × dataset × ε (seeds 2027000–2027009). Priors and the split are fixed; only the mechanism's randomness changes.
- **H1:** for each dataset at ε = 1, one-sided Welch t-test on log M1: H0: mean(log M1_TrajPE) − mean(log M1_comp) ≥ log 1.10.
- **H2:** for each dataset at ε = 1, one-sided Welch t-test on log M2: H0: difference ≥ 0.
- **Multiplicity:** the 10 primary tests (5 datasets × H1, H2) form one Holm family at α = 0.05.
- **Decision rule, stated now:** H1 is *supported* if it is rejected in at least 4 of 5 datasets; H2 likewise. Any other outcome is reported as not supported, whatever the secondary results.
- Effect sizes are reported as ratios of geometric means with 95% CIs for every test, significant or not.
- **Secondary analyses (labelled as such):** other ε values; each model family's prior alone; the three independent named priors per family (between-prior spread); the hidden-name prior (no city name, 120 × 120 grid of 500 m); the best baseline per dataset chosen after the fact (a stricter, post hoc comparison); all other baselines; road matching of every method's output to a public road network for Beijing, applied identically to all methods, if such a network can be obtained.

## 9. Leakage and privacy checks

- **Prior memorisation:** share of prior points within 50 m of a real venue / GPS point in the reference half, against the same share after shifting the prior by a random 5 km offset (100 shifts). Reported for every family; a ratio above 2 is flagged in the paper.
- **City-knowledge control:** each check-in city is also run with a prior written for a *different* city (Stockholm ↔ Austin, SF ↔ LA), relocated to the box centre.
- **Empirical audit:** end-to-end white-box audit as in v1 at a size where m varies (2500 vs 2501 persons from the Austin private half), threshold chosen on half the runs and the bound computed on the other half.
- **Unit tests** for sensitivity, noise calibration and budget split run in CI before every result run.

## 10. Deviations, failures and stopping

- A crashed run is rerun with the same seed, at most 3 times; if it still fails, it is reported as missing.
- No dataset, metric, comparator, margin, decision rule or seed may be changed after the tag. Any unavoidable change is written to `DEVIATIONS.md` before the affected run, with date and reason.
- All results, including ones against our hypotheses, go into the paper.
