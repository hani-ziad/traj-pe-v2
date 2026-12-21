"""Traj-PE on the held-out data (plan sections 5 and 8). usage: python3 scripts/run_trajpe.py ARM EPS [EPS...]
ARM: primary            union of the three families' named rep1 priors (the confirmatory arm)
     fam:<family>:<rep>  one family's named prior, rep 1..3 (secondary)
     hidden:<family>     one family's hidden-name prior (secondary)
     swap                prior written for another city (Stockholm<->Austin, SF<->LA), named rep1 union (secondary)
     prioronly           the primary prior with the last-round edit, no data used (reference; EPS ignored)
     floor               private half itself scored against the reference half (noise floor; EPS ignored)
     oneday              primary prior, but Traj-PE gets the baselines' input: one day per person (exploratory fairness check)
     prioronly:<spec>     any prior (primary | fam:f:r | hidden:f | swap) with the last-round edit, no data (revision 1)
     prioronly_raw:<spec> the same prior without any edit (revision 1)
     nodata:<spec>        Traj-PE on that prior with the private days replaced by uniform random days (revision 1)
     splitK               primary arm on person split K (seed 20261221 + K), exploratory (revision 1)
     forceT1              primary arm with one vote round forced (ablation of the small-signal switch, revision 1)
     landaware            primary arm, but an edit that puts a point on water (public 1 km land mask) is redrawn, up to
                          10 tries, else the day is kept unedited (post-review variant, exploratory; public data only)
     prior:<spec>         Traj-PE on any prior spec, incl. hiddenshift:<f> (hidden prior moved 12 km off centre) and uniform (no model) (revision 2)
     puredp               primary prior, pure eps-DP variant with Laplace votes (revision 2)
10 runs (seeds 2027000-2027009) per dataset x eps; resumable. Results: results/trajpe_<ARM>.json"""
import sys, os, json, time, pickle, traceback, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import trajpe as TP, metrics as M, priors as PR
def TP_uniform(n, rng):
    out = []
    for _ in range(n):
        L = int(rng.integers(2, 9)); out.append(np.c_[rng.uniform(-30, 30, (L, 2)), np.sort(rng.uniform(0, 24, L))])
    return out
DATA = "/home/claude/v2/data"; DSETS = ["stockholm", "austin", "sf", "la", "beijing"]
SWAP = {"stockholm": "austin", "austin": "stockholm", "sf": "la", "la": "sf", "beijing": None}
arm, EPS = sys.argv[1], [float(e) for e in sys.argv[2:]] or [1.0]
OUT = f"/home/claude/traj-pe-v2/results/trajpe_{arm.replace(':', '_')}.json"
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def save(): json.dump(res, open(OUT + ".tmp", "w")); os.replace(OUT + ".tmp", OUT)
def prior_spec(spec, ds):
    """spec: primary | fam:<f>:<r> | hidden:<f> | swap"""
    if spec == "primary": return PR.primary(ds)
    if spec.startswith("fam:"): _, f, r = spec.split(":"); return PR.load(f, ds, "named", int(r))[0]
    if spec.startswith("hidden:"): return PR.load(spec.split(":")[1], ds, "hidden", 1)[0]
    if spec == "swap": return PR.primary(SWAP[ds]) if SWAP[ds] else None
    if spec.startswith("hiddenshift:"):      # hidden-name prior moved 12 km off the box centre (revision 2): tests the centring confound
        P = PR.load(spec.split(":")[1], ds, "hidden", 1)[0]; g = np.random.default_rng({"stockholm": 1, "austin": 2, "sf": 3, "la": 4, "beijing": 5}[ds])
        a = g.uniform(0, 2 * np.pi); off = 12.0 * np.array([np.cos(a), np.sin(a)])
        out = [np.c_[t[:, :2] + off, t[:, 2]] for t in P]; return [t for t in out if (np.abs(t[:, :2]) <= 30).all()]
    if spec == "uniform":                     # no language model at all: 600 uniform random days as the prior (revision 2)
        g = np.random.default_rng(424242); return TP_uniform(600, g)
def prior_for(ds):
    for pre in ("prioronly:", "prioronly_raw:", "nodata:", "prior:"):
        if arm.startswith(pre): return prior_spec(arm[len(pre):], ds)
    if arm in ("primary", "prioronly", "oneday", "forceT1", "puredp", "landaware") or arm.startswith("split"): return PR.primary(ds)
    if arm.startswith("fam:"): _, f, r = arm.split(":"); return PR.load(f, ds, "named", int(r))[0]
    if arm.startswith("hidden:"): return PR.load(arm.split(":")[1], ds, "hidden", 1)[0]
    if arm == "swap":
        o = SWAP[ds]
        if o is None: return None
        P = PR.primary(o); return P           # same km frame: each prior is already centred on its own box centre
    return None
if arm in ("prioronly", "floor") or arm.startswith("prioronly"): EPS = [0.0]
SPLIT = int(arm[5:]) if arm.startswith("split") else None     # splitK: person split with seed 20261221 + K (exploratory)
CUR = {}
if arm == "landaware":
    import math
    from global_land_mask import globe
    _vary = TP.vary
    def _onland(t):
        lat0, lon0 = PR.CENTRE[CUR["ds"]]; lat = lat0 + t[:, 1] / 111.2; lon = lon0 + t[:, 0] / (111.2 * math.cos(math.radians(lat0)))
        return bool(globe.is_land(lat, lon).all())
    def _vary_land(t, rng, s_km, s_h):
        for _ in range(10):
            v = _vary(t, rng, s_km, s_h)
            if _onland(v): return v
        return t.copy()
    TP.vary = _vary_land
if arm == "forceT1": TP.small_signal = lambda n_hat, ev, delta=TP.DELTA, thr=150: (1, int(np.clip(n_hat / TP.sigma_for(ev, delta, 1), 50, TP.ncand(n_hat))))
for e in EPS:
    for s in range(10):
        for ds in DSETS:
            key = f"{ds}|eps{e:g}|s{s}"
            if key in res: continue
            d = pickle.load(open(f"{DATA}/{ds}.pkl", "rb")); sp = np.array(d["split"])
            if SPLIT is not None:
                ppl = sorted(set(d["uid"])); g2 = np.random.default_rng(20261221 + SPLIT)
                pv = set(np.array(ppl)[g2.permutation(len(ppl))[: len(ppl) // 2]].tolist()); sp = np.array(["private" if u in pv else "reference" for u in d["uid"]])
            P = [t for t, x in zip(d["trajs"], sp) if x == "private"]; U = [u for u, x in zip(d["uid"], sp) if x == "private"]
            R = [t for t, x in zip(d["trajs"], sp) if x == "reference"]
            t0 = time.time(); rng = np.random.default_rng([2027000 + s, 1]); CUR["ds"] = ds
            try:
                if arm == "floor": syn, info = P, {}
                else:
                    prior = prior_for(ds)
                    if prior is None: continue
                    if arm == "prioronly" or arm.startswith("prioronly:"): syn, info = TP.prior_only(prior, min(len(set(U)), 5000), rng), {}
                    elif arm.startswith("prioronly_raw:"): syn, info = [prior[i] for i in rng.integers(len(prior), size=min(len(set(U)), 5000))], {}
                    elif arm.startswith("nodata:"):        # data-independent control: same mechanism, private input replaced by uniform random days
                        fake = TP_uniform(len(set(U)), rng); syn, info = TP.run(fake, list(range(len(fake))), prior, e, rng)
                    elif arm == "oneday":
                        import baselines as BL
                        one = BL.one_day_per_person(P, U, np.random.default_rng(20261221 + s))
                        syn, info = TP.run(one, list(range(len(one))), prior, e, rng)
                    elif arm == "puredp": syn, info = TP.run_pure(P, U, prior, e, rng)
                    else: syn, info = TP.run(P, U, prior, e, rng)
                r = M.primary(R, syn); r.update(M.secondary(R, syn)); r.update(info); r["sec"] = time.time() - t0
            except Exception as ex:
                r = {"error": repr(ex)[-300:]}; traceback.print_exc()
            res[key] = r; save(); print(arm, key, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("density_jsd", "trip_jsd", "T", "m", "sec", "error")}, flush=True)
print("ALL DONE")
