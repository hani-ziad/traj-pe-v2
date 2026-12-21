"""Exploratory check (third review round): why does the DP-VAE baseline's error rise with epsilon?
Stockholm, 3 seeds, eps = 0.5, 1, 4 and no privacy (same model, no noise or clipping). For each release: density / trip
error against the reference half and against the training days, and the spread (SD of x, km) of the released points.
Writes results/dpvae_diagnostic.json."""
import sys, os, json, pickle, numpy as np, torch, torch.nn as nn
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import baselines as B, metrics as M
def nonprivate(inp, n_out, seed, epochs=30, bs=256, K=8):
    torch.set_num_threads(1); torch.manual_seed(seed)
    def feat(t):
        idx = np.linspace(0, len(t) - 1, K); lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, len(t) - 1); w = (idx - lo)[:, None]
        r = t[lo] * (1 - w) + t[hi] * w
        return np.r_[r[:, 0] / 30, r[:, 1] / 30, r[:, 2] / 24, min(len(t), 24) / 12]
    X = torch.tensor(np.array([feat(t) for t in inp], np.float32)); d = X.shape[1]; z = 8; h = 128
    enc = nn.Sequential(nn.Linear(d, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 2 * z))
    dec = nn.Sequential(nn.Linear(z, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, d))
    opt = torch.optim.Adam(list(enc.parameters()) + list(dec.parameters()), 1e-3)
    for _ in range(epochs):
        for i in torch.randperm(len(X)).split(bs):
            x = X[i]; mu, lv = enc(x).chunk(2, -1); rec = dec(mu + torch.randn_like(mu) * (0.5 * lv).exp())
            loss = ((rec - x) ** 2).sum(1).mean() * 10 + (-0.5 * (1 + lv - mu ** 2 - lv.exp()).sum(1)).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad(): G = dec(torch.randn(n_out, z)).numpy()
    out = []
    for x in G:
        xs, ys = np.clip(x[:K] * 30, -30, 30), np.clip(x[K:2 * K] * 30, -30, 30); hs = np.sort(np.clip(x[2 * K:3 * K] * 24, 0, 23.99))
        L = int(np.clip(round(x[-1] * 12), 3, 12)); s = np.linspace(0, K - 1, L)
        out.append(np.c_[np.interp(s, np.arange(K), xs), np.interp(s, np.arange(K), ys), np.interp(s, np.arange(K), hs)])
    return out
d = pickle.load(open("/home/claude/v2/data/stockholm.pkl", "rb"))
P = [t for t, s in zip(d["trajs"], d["split"]) if s == "private"]; U = [u for u, s in zip(d["uid"], d["split"]) if s == "private"]
R = [t for t, s in zip(d["trajs"], d["split"]) if s == "reference"]; res = {}
for s in range(3):
    one = B.one_day_per_person(P, U, np.random.default_rng(20261221 + s)); n_out = len(one)
    for e in (0.5, 1.0, 4.0, None):
        syn = nonprivate(one, n_out, 2027000 + s) if e is None else B.dp_vae(one, 0.95 * e, n_out, 2027000 + s)
        a, b = M.primary(R, syn), M.primary(one, syn); sd = float(np.concatenate([t[:, 0] for t in syn]).std())
        res.setdefault(str(e), []).append(dict(ref_density=a["density_jsd"], ref_trip=a["trip_jsd"], train_density=b["density_jsd"], train_trip=b["trip_jsd"], sd_x=sd))
        print(s, e, {k: round(v, 3) for k, v in res[str(e)][-1].items()}, flush=True)
res["train_sd_x"] = float(np.concatenate([t[:, 0] for t in one]).std())
json.dump(res, open("/home/claude/traj-pe-v2/results/dpvae_diagnostic.json", "w"), indent=1)
print({k: {m: round(float(np.mean([r[m] for r in v])), 3) for m in v[0]} for k, v in res.items() if k != "train_sd_x"}, res["train_sd_x"])
