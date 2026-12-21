# Reviews of the v2 draft (21 Dec 2026)

## Self-review (before outside reviews) — fixed in the draft
- Hidden-name priors also beat the comparator in all five cities (added).
- Post hoc best baseline per city (planned secondary) reported.
- PrivTrace at ε = 2 and 4 compared; LA at ε = 2 is the one exception on density (added).
- Inference is conditional on the fixed split, priors and data (limitation added).
- "Same public information" overstated: Traj-PE's prior is its own public input (reworded).
- Plan's disclosure said priors started "a few hours" before the freeze; the log says 8 minutes (corrected, logged in DEVIATIONS.md).

## Gemini (Neon, thinking High): major revision (borderline reject), confidence 4/5
Ranked weaknesses and asked fixes:
1. HRNet and DP-STTS missing ("convenience excuses"). Fix: rent a cloud GPU for HRNet; run DP-STTS on regularly sampled GeoLife without thinning, or add DPTraj-PM.
2. Prior-only beats Traj-PE; the "data help when the model knows little" defence is unproven because prior-only errors of the hidden-name and swapped priors are not reported; no post-cutoff or shifted dataset.
3. Audit has no power (lower bound 0.01). Fix: worst-case canary (weight 1, single day, aligned to a surviving candidate, hours packed), multi-canary audit (Steinke et al. 2023) and a bug-injected positive control (e.g., σ halved).
4. Unequal assumptions: baselines 1 day/person vs Traj-PE all days; prompts carry era, modality and length hints that fingerprint the datasets. Fix: make one-day input primary or give baselines multi-day input; ablate prompt hints; stop saying "equal contribution bounds".
5. Pre-registration integrity: private Git tag, commit dates forgeable; prior generation overlapped. Fixed split = pseudoreplication. Fix: OSF/AsPredicted; call it an internal frozen protocol unless externally timestamped; ≥5 random splits and all three draws; qualify p-values in 5.1.
6. Reporting and geo rigour: no maps, 3 km cells, missing full tables (all ε, secondary metrics, families × draws, Gemini/DeepSeek hidden priors). Fix: appendix tables, residual maps, top OD flows, finer grid in main text.
Inconsistencies: Beijing prior-only ties (not "every city"); "equal contribution bound" wording; priors exceed 40 lines per call; memorisation check used only rep1 priors; hidden-name claim not verifiable from Table 3; LA/SF ε = 4 not reported; baselines' budget split not stated; raw prior not reported; cost/runtime not reported; Beijing swap missing.
Status of earlier concerns: (1) partial, (2) addressed with caveats, (3) partial, (4) addressed in design, under-reported, (5) addressed, (6) half, (7) substantively unaddressed.

## Elicit (research agent): major revision, confidence moderate
1. Registration and provenance not independently verifiable (it read 21 Dec 2026 as a future date). Fix: immutable registration, timestamps, model versions, request logs; say what was inspected before the freeze; otherwise call results exploratory.
2. Private-data contribution overstated: similar scores across priors in two cities do not prove the votes caused accuracy. Fix: prior-only results for every named, hidden and swapped prior, plus data-independent and shuffled-vote controls, each compared with its own voted release; narrow the wording until then.
3. Competitive test incomplete: HRNet and DP-STTS missing, no road-aware baseline; no full city × method × budget matrix. Fix: run at least one road-aware and one deep comparator, or narrow title/abstract/conclusions and leave the request open.
4. "Equal assumptions" too strong (LLM prior, all days vs one day). Fix: state exactly what each method receives; matched one-day comparisons.
5. Statistics and audit: fixed split → conditional inference; audit weak; joint 95% bound not shown. Fix: run-level results, exact adjusted p-values, repeated splits/person resampling (exploratory), audit likelihood and bound code, more neighbouring pairs, release scope of evaluation statistics.
Inconsistencies: Beijing prior-only tie; hidden-name claim needs a per-city table; LDPTrace is not "worst everywhere" (SF trip, Beijing trip); "noise floor" is not a lower bound, rename; LA ε = 2 is a near-tie, not an exception; list the 50 secondary tests; ablate before attributing the LA jump to the round switch.
Earlier concerns: plan partial (pending verification); providers addressed; equal assumptions partial; families substantially addressed; held-out scoring addressed; road/deep + all ε partial; audit attempted but weak.

# Round 2 (revised draft, 21 Dec 2026)

## Gemini: major revision (borderline reject), 4/5
1. PrivTrace numbers at ε = 1 differ between the main tables and the appendix tables → real bug: `summarize.py` merged the five extra-split comparator runs into the frozen-split cells of the appendix tables. Fixed (split files excluded); the main tables and the confirmatory analysis were never affected.
2. Box-centring confound: all boxes are centred on downtown, so even a hidden-name prior that puts its centre in the middle looks good. Fix asked: hidden prior moved off-centre; a non-LLM public prior.
3. Contamination and registration authority: 36/36 flags; "pre-registered" wording; test a post-cutoff dataset or verbatim-recall check.
4. No road-aware/deep baseline; (ε, δ) vs pure ε asymmetry.
5. Audit cannot see a 2× bug and never probes the 1↔5 round switch (n ≈ 800).
6. Non-monotone ε in LA (also ε = 4) and SF; no geographic validity (points on water); include maps.
7. Dispersion, σ1 undefined, raw secondary values incl. hour error, model IDs pinned.
Inconsistencies: range queries "every city" (Beijing n.s.); "within 0.01" (trip spans 0.018); LA ε = 2 also DP Markov lower; hour numbers not in a table; "noise floor" label left in a table.

## Elicit: major revision, medium (monthly quota now used up)
1. Same comparator mismatch → fix and say which runs.
2. Gain over a strong prior is negative for density: put prior-only beside the main result, paired differences with uncertainty, frame as correction of weak priors.
3. Parity and SOTA coverage incomplete (no road-aware/deep; one day vs all days; no comparable public prior for baselines). A fixed noise multiplier alone is not decisive for HRNet; the real-start leak is.
4. Contamination cannot be excluded; state the DP claim is conditional on a fixed prior and does not cover what the model already knows; distinguish the DP release from published evaluation scores.
5. Statistics/audit: run-level data, unadjusted vs adjusted intervals, clustered uncertainty, audit likelihood and bound code, power across noise scales.
Corrections: range queries, family claim, LA ε = 2 near-tie (AdaTrace and DP Markov lower), best-baseline ratio for LA.

## Round 3 (21 Dec 2026): independent reviewer agent (Gemini not reachable: PC offline; Elicit quota used up)
Verdict: major revision, confidence 4/5. 60+ numbers checked against results files; all matched except three (post hoc best-baseline trip range after adding DP-VAE/DPTraj-PM; Stockholm families max 0.104; prior hour error 0.078-0.115), now fixed. Overclaims fixed: Beijing priors not flagged; "strongest PrivTrace setting"; "did not depend on the choice of comparison"; "does not rest on one model".
Remaining (not fixed): prior alone beats Traj-PE on density in 4/5 cities and is not a tested hypothesis; comparator near the floor in small cities, no prior-using baseline; fairness asymmetry and memorisation; utility falls with more budget in LA/SF; small n and 3 km grid; weak audit (0.37); self-registered protocol and many exploratory analyses.

## Rounds A and B after reframing for Applied Sciences (21 Dec 2026, reviewer agents)
- A: major revision (framing, mentions of earlier reviews, unfindable earlier study, abstract overclaims, authorship trace in PREREGISTRATION.md). Fixed except the authorship trace, which needs Hani (frozen file lists four colleagues).
- B: minor revision, 4/5; 10 number sets checked, all match. Fixes applied: LDPTrace count wording, tag date (20 Dec 20:27 UTC), near-tie wording, repeated LA text, edit definition, abstract wording and exploratory label, appendix history removed. Open: make the prereg-v1 tag/reviewer link available.

## Gemini (Neon, thinking High), 21 Dec 2026, Applied Sciences framing
Minor revision, 4/5. Asked for: self-contained method (embedding, candidate init, edit, hour mapping) and metric definitions; DP-VAE error rising with eps explained; short privacy argument and the delta used in the audit bound; p-values caveat under Table 2; city-swap pairs; repository link; deviations list complete; rounding of hour error; abstract wording. All applied.

## Round of 21 Dec 2026 (after the switch to four authors): own review + Gemini (Neon, High)
- Own review (read the full text against code and result files). Fixed: a false sentence about DP-STTS ("Because our thinning caused this"); single-round step sizes (0.75 h, as in the code); edit details; "light edit" undefined; LDPTrace "separate table"; DP-VAE "two small cities"; baselines wrongly all called pure DP (DP Markov and DP-VAE are (eps, delta)); a misplaced sentence; hour-error rounding. New diagnostic (scripts/dpvae_diagnostic.py): the DP-VAE's rising error is collapse towards the centre under clipping, not overfitting; non-private version reaches 0.101 / 0.389 in Stockholm.
- Gemini: minor revision, 4/5; no arithmetic contradictions found. Applied: DP-VAE removed from the headline "beat" claims; metric definitions; zero-vote fallback; budget table; two new figures (fig_source, fig_eps); baseline settings and development-study appendix; claims scoped to data-only baselines and small-city floor flagged in 5.1; audit confidence level and composition slack; comparator not always best planned baseline (numbers given); hidden-name claim qualified; secondary summary balanced; "random-data control" vs "uniform-prior start" labels; 300-call arithmetic; development city named.
- Not done: a prior-informed baseline (new method design; left as limitation 11); tuning the DP-VAE (reported as untuned with its diagnostic).

## Final Gemini round (21 Dec 2026, Neon High) on the version with the prior-mixture baseline
Minor revision, 4/5; framing "strongly supported". Applied: DP Markov sensitivity bug (real: noise assumed sqrt(13), true bound sqrt(63)) fixed and all its runs repeated; pure-DP variant specified; H1/H2 scoped to data-only baselines in the Introduction; Gowalla-only limitation; best-baseline comparison restricted to data-only baselines without the untuned DP-VAE; Algorithm 1 block; audit table; token cost per prior; 75% mixture wording; dagger for the one-day arm; "prior alone" clarified; "after voting"; L_1 notation.
