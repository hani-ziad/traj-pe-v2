"""Exploratory (third review round): a baseline that also uses the model prior, by naive fusion.
The comparator's release (PrivTrace, fixed L1, same input, budget and seeds as scripts/run_baselines.py) is mixed with
prior days (one round of the model-free edit, as in the prior-only arm): a share lam of the n_out released days comes
from the prior, the rest from PrivTrace. Mixing a DP release with public data is post-processing, so the guarantee
is PrivTrace's. lam is not tuned (tuning it on private data would cost budget): 0.5 is the headline, 0.25 and 0.75 are
reported as a sensitivity check. Priors: the primary named prior and Claude's hidden-name prior.
Writes results/prior_mix.json (resumable). Never run together with another PrivTrace job."""
import sys, os, json, time, pickle, traceback, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import baselines as B, metrics as M, trajpe as TP, priors as PR
DATA = "/home/claude/v2/data"; OUT = "/home/claude/traj-pe-v2/results/prior_mix.json"; e = 1.0
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def save(): json.dump(res, open(OUT + ".tmp", "w")); os.replace(OUT + ".tmp", OUT)
for s in range(10):
    for ds in ["stockholm", "austin", "sf", "la", "beijing"]:
        if f"{ds}|mix_primary_0.5|eps1|s{s}" in res: continue
        d = pickle.load(open(f"{DATA}/{ds}.pkl", "rb"))
        P = [t for t, sp in zip(d["trajs"], d["split"]) if sp == "private"]; U = [u for u, sp in zip(d["uid"], d["split"]) if sp == "private"]
        R = [t for t, sp in zip(d["trajs"], d["split"]) if sp == "reference"]
        one = B.one_day_per_person(P, U, np.random.default_rng(20261221 + s)); rng = np.random.default_rng([2027000 + s, 7])
        n_hat, n_out, e_m = B.noisy_size(len(one), e, rng); pt = None; t0 = time.time()
        for _ in range(3):
            try: pt = B.privtrace([t[:, :2] for t in one], e_m, n_out, "fixedL1"); break
            except Exception: traceback.print_exc()
        if pt is None: print("FAILED", ds, s, flush=True); continue
        pt = [np.c_[t[:, :2], np.full(len(t), 12.0)] for t in pt if len(t) >= 1]
        r = M.primary(R, pt); r.update(M.secondary(R, pt)); r["hour_jsd"] = None; res[f"{ds}|privtrace_rerun|eps1|s{s}"] = r
        for pname, prior in (("primary", PR.primary(ds)), ("hidden_claude", PR.load("claude", ds, "hidden", 1)[0])):
            g = np.random.default_rng([2027000 + s, 99]); pri = TP.prior_only(prior, len(pt), g)
            for lam in (0.25, 0.5, 0.75):
                k = int(round(lam * len(pt))); keep = g.choice(len(pt), size=len(pt) - k, replace=False)
                syn = pri[:k] + [pt[i] for i in keep]
                r = M.primary(R, syn); r.update(M.secondary(R, syn)); r["hour_jsd"] = None; r["n_out"] = len(syn)
                res[f"{ds}|mix_{pname}_{lam:g}|eps1|s{s}"] = r
        save(); print(ds, s, "%.0fs" % (time.time() - t0), {k.split("|")[1]: round(v["density_jsd"], 3) for k, v in res.items() if k.startswith(ds + "|") and k.endswith(f"|s{s}")}, flush=True)
print("ALL DONE")
