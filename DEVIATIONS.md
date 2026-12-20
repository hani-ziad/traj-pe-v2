# Deviations from the frozen plan

Every change to `PREREGISTRATION.md` after tag `prereg-v1` is listed here, with the date, the reason and the runs it affects. An empty list means no deviation.

| Date | Section | Change | Reason | Runs affected |
|---|---|---|---|---|

## Implementation notes (not changes to the plan)

- 2026-12-21. PrivTrace's own level-1 rule (`floor(sqrt(points/600))`) stops with "need no dividing" when a dataset has fewer than about 2,400 points (SF, LA, Beijing private halves with one day per person). The wrapper then uses the smallest split, 2 x 2. This only affects the secondary configurations "default" and "tuned"; the pre-named comparator fixes L1 = 4 and never uses the rule. PrivTrace's code is unchanged.
- 2026-12-21. PrivTrace normally takes the study area from the min/max of the private points; the wrapper gives it the public ±30 km box instead, as the plan requires for every method (section 4).
- 2026-12-21. DP-Markov is v1's code unchanged; it never writes trajectories shorter than 3 points, while v2 data keep days with 2 records. This handicaps it on the points-per-trajectory metric only.
