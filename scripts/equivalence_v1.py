"""Plan section 5(b): the v2 implementation on v1 city B (29,999 users, one day each), eps = 1, 10 runs, without
hour calibration (as in v1's frozen method). Pass if the 10-run means of density and trip error lie inside the
v1 10-run ranges (density 0.0541-0.0648, trip 0.2373-0.2599; v1 results/rev3_trajpe.json). Uses v1 data and v1 metrics."""
import sys, json, numpy as np
sys.path.insert(0, "/home/claude/traj-pe/src"); sys.path.insert(1, "/home/claude/traj-pe-v2/src")
_argv = sys.argv; sys.argv = [_argv[0], "none"]
import rev3_trajpe as R3
sys.argv = _argv
import trajpe as V2
from metrics import evaluate  # v1 metrics (first on the path)
allT, _, prior, timed = R3.sample("cityB_user"); n = len(allT)
res = []
for s in range(10):
    priv = R3.subset(allT, n, s); g = np.random.default_rng(2027100 + s)
    syn, info = V2.run(priv, np.arange(len(priv)), prior, 1.0, g, hour_cal=False)
    r = evaluate(priv, syn, with_time=False); res.append({"density_jsd": r["density_jsd"], "trip_jsd": r["trip_jsd"], **info}); print(s, res[-1], flush=True)
d = np.mean([r["density_jsd"] for r in res]); t = np.mean([r["trip_jsd"] for r in res])
ok = 0.0541 <= d <= 0.0648 and 0.2373 <= t <= 0.2599
out = {"runs": res, "mean_density": d, "mean_trip": t, "pass": bool(ok)}
json.dump(out, open("/home/claude/traj-pe-v2/results/equivalence_v1.json", "w"), indent=1)
print("mean density %.4f trip %.4f  PASS=%s" % (d, t, ok))
