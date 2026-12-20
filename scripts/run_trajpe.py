"""Traj-PE on the held-out data (plan sections 5 and 8). usage: python3 scripts/run_trajpe.py ARM EPS [EPS...]
ARM: primary            union of the three families' named rep1 priors (the confirmatory arm)
     fam:<family>:<rep>  one family's named prior, rep 1..3 (secondary)
     hidden:<family>     one family's hidden-name prior (secondary)
     swap                prior written for another city (Stockholm<->Austin, SF<->LA), named rep1 union (secondary)
     prioronly           the primary prior with the last-round edit, no data used (reference; EPS ignored)
     floor               private half itself scored against the reference half (noise floor; EPS ignored)
     oneday              primary prior, but Traj-PE gets the baselines' input: one day per person (exploratory fairness check)
10 runs (seeds 2027000-2027009) per dataset x eps; resumable. Results: results/trajpe_<ARM>.json"""
import sys, os, json, time, pickle, traceback, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import trajpe as TP, metrics as M, priors as PR
DATA = "/home/claude/v2/data"; DSETS = ["stockholm", "austin", "sf", "la", "beijing"]
SWAP = {"stockholm": "austin", "austin": "stockholm", "sf": "la", "la": "sf", "beijing": None}
arm, EPS = sys.argv[1], [float(e) for e in sys.argv[2:]] or [1.0]
OUT = f"/home/claude/traj-pe-v2/results/trajpe_{arm.replace(':', '_')}.json"
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def save(): json.dump(res, open(OUT + ".tmp", "w")); os.replace(OUT + ".tmp", OUT)
def prior_for(ds):
    if arm in ("primary", "prioronly", "oneday"): return PR.primary(ds)
    if arm.startswith("fam:"): _, f, r = arm.split(":"); return PR.load(f, ds, "named", int(r))[0]
    if arm.startswith("hidden:"): return PR.load(arm.split(":")[1], ds, "hidden", 1)[0]
    if arm == "swap":
        o = SWAP[ds]
        if o is None: return None
        P = PR.primary(o); return P           # same km frame: each prior is already centred on its own box centre
    return None
if arm in ("prioronly", "floor"): EPS = [0.0]
for e in EPS:
    for s in range(10):
        for ds in DSETS:
            key = f"{ds}|eps{e:g}|s{s}"
            if key in res: continue
            d = pickle.load(open(f"{DATA}/{ds}.pkl", "rb")); sp = np.array(d["split"])
            P = [t for t, x in zip(d["trajs"], sp) if x == "private"]; U = [u for u, x in zip(d["uid"], sp) if x == "private"]
            R = [t for t, x in zip(d["trajs"], sp) if x == "reference"]
            t0 = time.time(); rng = np.random.default_rng([2027000 + s, 1])
            try:
                if arm == "floor": syn, info = P, {}
                else:
                    prior = prior_for(ds)
                    if prior is None: continue
                    if arm == "prioronly": syn, info = TP.prior_only(prior, min(len(set(U)), 5000), rng), {}
                    elif arm == "oneday":
                        import baselines as BL
                        one = BL.one_day_per_person(P, U, np.random.default_rng(20261221 + s))
                        syn, info = TP.run(one, list(range(len(one))), prior, e, rng)
                    else: syn, info = TP.run(P, U, prior, e, rng)
                r = M.primary(R, syn); r.update(M.secondary(R, syn)); r.update(info); r["sec"] = time.time() - t0
            except Exception as ex:
                r = {"error": repr(ex)[-300:]}; traceback.print_exc()
            res[key] = r; save(); print(arm, key, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("density_jsd", "trip_jsd", "T", "m", "sec", "error")}, flush=True)
print("ALL DONE")
