"""Baselines under the plan's equal assumptions (PREREGISTRATION.md sections 4 and 6).

Each baseline gets: one day per person (drawn uniformly), the public +-30 km box, and a budget of 0.95 eps after the
noisy size (0.05 eps, Laplace) that sets how many trajectories it outputs, min(n_hat, 5000). Settings are v1's.
Third-party code is unchanged and lives outside this repository (paths below); only wrappers are ours:
  PrivTrace  github.com/DpTrace/PrivTrace (wrapper baselines/privtrace_run_v2.py: public box, output count, fixed L1)
  AdaTrace   github.com/git-disl/AdaTrace (v1 Run.java)
  LDPTrace   github.com/yuntaod/LDPTrace (wrapper baselines/ldptrace_run_seeded.py: varied seed)
  DP-Markov  our v1 implementation (one day per person, Gaussian mechanism)
"""
import os, sys, re, time, pickle, subprocess, numpy as np
V1 = "/home/claude/trajpe"; PT = f"{V1}/baselines_privtrace"; AD = f"{V1}/baselines_adatrace"
AJ = f"{V1}/ext/git-disl_AdaTrace"; LD = f"{V1}/ext/yuntaod_LDPTrace/LDPTrace"
sys.path.append("/home/claude/traj-pe/src")   # v1 dp_markov only; v2 modules come first

def one_day_per_person(T, uid, rng):
    uid = np.asarray(uid); out = []
    for u in np.unique(uid):
        idx = np.flatnonzero(uid == u); out.append(T[rng.choice(idx)])
    return out

def write(T, fn):
    with open(fn, "w") as f:
        for i, t in enumerate(T): f.write(f"#{i}:\n>0:" + "".join(f"{p[0]:.3f},{p[1]:.3f};" for p in t) + "\n")

def read(fn):
    out = []
    for line in open(fn):
        if line[:1] == ">":
            v = [float(x) for x in re.split("[,;]+", line[3:].strip()) if x]
            if len(v) >= 4: out.append(np.array(v).reshape(-1, 2))
    return out

def privtrace(inp, eps, n_out, config):
    """config: 'default' (inner 200), 'tuned' (inner 100), 'fixedL1' (L1 = 4, inner 200; the plan's comparator)."""
    inner = {"default": 200, "tuned": 100, "fixedL1": 200}[config]
    env = dict(os.environ, PT_L1="4" if config == "fixedL1" else "0", PT_BOX="30")
    write(inp, f"{PT}/datasets/v2_in.dat")
    r = subprocess.run([sys.executable, "run_v2.py", "--dataset_file_name=v2_in.dat", f"--total_epsilon={eps}",
                        f"--subdividing_inner_parameter={inner}", f"--trajectory_number_to_generate={n_out}"],
                       cwd=PT, capture_output=True, text=True, timeout=1200, env=env)   # a run that hangs is a failure (plan: up to 3 tries)
    if r.returncode: raise RuntimeError(r.stderr[-400:])
    return read(f"{PT}/generated_tras.txt")

def adatrace(inp, eps, n_out, rng):
    write(inp, f"{AD}/in.dat")
    r = subprocess.run(["java", "-Xmx5g", "-cp", f"build:{AJ}/commons-math3-3.4.1.jar:{AJ}/kd.jar", "Run", "in.dat", str(eps), "out.dat"],
                       cwd=AD, capture_output=True, text=True, timeout=3600)
    if r.returncode: raise RuntimeError(r.stderr[-400:])
    out = read(f"{AD}/out.dat")
    return [out[i] for i in rng.choice(len(out), size=min(n_out, len(out)), replace=False)]

def ldptrace(inp, eps, n_out, seed, rng):
    write(inp, f"{LD}/data/oldenburg.dat"); time.sleep(1.1)
    for f in os.listdir(f"{LD}/data/oldenburg"):
        if f.startswith("syn_"): os.remove(f"{LD}/data/oldenburg/{f}")
    if os.path.exists(f"{LD}/data/oldenburg_stats.json"): os.remove(f"{LD}/data/oldenburg_stats.json")
    r = subprocess.run([sys.executable, "run_seeded.py", "--dataset", "oldenburg", "--epsilon", str(eps), "--re_syn"],
                       cwd=f"{LD}/code", capture_output=True, text=True, timeout=3600, env=dict(os.environ, LDP_SEED=str(seed)))
    fs = [f for f in os.listdir(f"{LD}/data/oldenburg") if f.startswith("syn_")]
    if not fs: raise RuntimeError((r.stderr or r.stdout)[-500:])
    out = [np.asarray(t, float).reshape(-1, 2) for t in pickle.load(open(f"{LD}/data/oldenburg/{fs[0]}", "rb")) if len(t)]
    return [out[i] for i in rng.choice(len(out), size=min(n_out, len(out)), replace=False)]

def dp_markov(inp_timed, eps, n_out, rng):
    import dp_markov as M
    return M.fit_sample(inp_timed, eps, rng, n_out=n_out)

def noisy_size(n_people, eps, rng):
    n_hat = max(100, int(round(n_people + rng.laplace(0, 1 / (0.05 * eps)))))
    return n_hat, min(n_hat, 5000), 0.95 * eps

# ---- added after the second review round (exploratory secondary baselines, not in the plan) ----
DPT_BIN = f"{V1}/ext/dptraj_build/dptraj"; DPT_W = "/home/claude/v2/dptraj_run"

def dptraj_pm(inp, eps, n_out, seed, rng, grid=6):
    """DPTraj-PM (Wang & Kankanhalli 2024, github.com/wnn5/DP-PrefixTreeMarkov), v1's Linux port, default settings
    (grid 6, maxLevel 3, epsPro 0.6). Points are cell centres; each is spread uniformly inside its cell (post-processing)."""
    os.makedirs(DPT_W + "/temp", exist_ok=True)
    with open(DPT_W + "/ori.txt", "w") as f:
        for i, t in enumerate(inp): f.write(f"#{i}:\n>0:" + "".join(f"{p[0]/100+100:.6f},{p[1]/100+40:.6f};" for p in t) + "\n")
    open(DPT_W + "/boundary.txt", "w").write("%.6f %.6f %.6f %.6f" % (100 - 0.3001, 100 + 0.3001, 40 - 0.3001, 40 + 0.3001))
    out = DPT_W + "/out.txt"
    if os.path.exists(out): os.remove(out)
    r = subprocess.run([DPT_BIN, DPT_W, str(eps), str(grid), out, str(seed)], capture_output=True, text=True, timeout=3600)
    if r.returncode or not os.path.exists(out): raise RuntimeError((r.stderr or r.stdout)[-400:])
    T = []
    for line in open(out):
        if line[:1] == ">":
            v = [float(x) for x in re.split("[,;]+", line[3:].strip()) if x]
            if len(v) >= 2: a = np.array(v).reshape(-1, 2); T.append(np.c_[(a[:, 0] - 100) * 100, (a[:, 1] - 40) * 100])
    h = 30.0 / grid; T = [np.clip(t + rng.uniform(-h, h, t.shape), -30, 30) for t in T]
    return [T[i] for i in rng.choice(len(T), size=n_out, replace=len(T) < n_out)]   # it writes about one day per input day; resampled to n_out (post-processing)

def dp_vae(inp_timed, eps, n_out, seed, epochs=30, bs=256, K=8):
    """Deep generative baseline: a small VAE trained with DP-SGD (Opacus, RDP accountant, delta 1e-5, clip 1.0),
    v1's model. One day per person, so example-level DP is person-level DP. Each day -> K points resampled along it
    (x/30, y/30, hour/24) + length/12; decoded days get 3-12 stops."""
    import torch, torch.nn as nn
    from opacus import PrivacyEngine
    torch.set_num_threads(1); torch.manual_seed(seed)
    def feat(t):
        idx = np.linspace(0, len(t) - 1, K); lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, len(t) - 1); w = (idx - lo)[:, None]
        r = t[lo] * (1 - w) + t[hi] * w
        return np.r_[r[:, 0] / 30, r[:, 1] / 30, r[:, 2] / 24, min(len(t), 24) / 12]
    X = np.array([feat(t) for t in inp_timed], np.float32); d = X.shape[1]; z = 8; hdim = 128
    class VAE(nn.Module):
        def __init__(s):
            super().__init__()
            s.enc = nn.Sequential(nn.Linear(d, hdim), nn.ReLU(), nn.Linear(hdim, hdim), nn.ReLU(), nn.Linear(hdim, 2 * z))
            s.dec = nn.Sequential(nn.Linear(z, hdim), nn.ReLU(), nn.Linear(hdim, hdim), nn.ReLU(), nn.Linear(hdim, d))
        def forward(s, x):
            mu, lv = s.enc(x).chunk(2, -1); return s.dec(mu + torch.randn_like(mu) * (0.5 * lv).exp()), mu, lv
    m = VAE(); opt = torch.optim.Adam(m.parameters(), 1e-3)
    dl = torch.utils.data.DataLoader(torch.utils.data.TensorDataset(torch.tensor(X)), batch_size=bs, shuffle=True)
    pe_ = PrivacyEngine(accountant="rdp")
    m, opt, dl = pe_.make_private_with_epsilon(module=m, optimizer=opt, data_loader=dl, target_epsilon=eps, target_delta=1e-5, epochs=epochs, max_grad_norm=1.0)
    for _ in range(epochs):
        for (x,) in dl:
            if len(x) == 0: continue
            rec, mu, lv = m(x)
            loss = ((rec - x) ** 2).sum(1).mean() * 10 + (-0.5 * (1 + lv - mu ** 2 - lv.exp()).sum(1)).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    assert pe_.get_epsilon(1e-5) <= eps + 1e-6
    with torch.no_grad(): G = m._module.dec(torch.randn(n_out, z)).numpy()
    out = []
    for x in G:
        xs, ys = np.clip(x[:K] * 30, -30, 30), np.clip(x[K:2 * K] * 30, -30, 30); hs = np.sort(np.clip(x[2 * K:3 * K] * 24, 0, 23.99))
        L = int(np.clip(round(x[-1] * 12), 3, 12)); s = np.linspace(0, K - 1, L)
        out.append(np.c_[np.interp(s, np.arange(K), xs), np.interp(s, np.arange(K), ys), np.interp(s, np.arange(K), hs)])
    return out

def dp_markov_fixed(priv, eps, rng, n_out, G=12, delta=1e-5):
    """DP first-order Markov baseline with a correct sensitivity bound (correction of 21 Dec 2026, see DEVIATIONS.md).
    The v1 code (dp_markov.fit_sample) added Gaussian noise for L2 sensitivity sqrt(13) but counted a person's first
    five transitions and first six hours with repeats, so one person could move one cell by 5 or 6 and the true bound
    was sqrt(1 + 1 + 25 + 36) = sqrt(63): the noise was too small for the stated budget. Here each person adds at most
    one count to each distinct transition and hour bin (and one start, one length), so sqrt(13) holds. Rest unchanged."""
    import trajpe as TP
    S = G * G; BOX = TP.BOX
    cell = lambda p: np.clip(((p[:, :2] + BOX) / (2 * BOX) * G).astype(int), 0, G - 1) @ np.array([G, 1])
    start = np.zeros(S); trans = np.zeros((S, S)); length = np.zeros(13); hour = np.zeros(24)
    for t in priv:
        c = cell(t); start[c[0]] += 1; length[min(len(t), 12)] += 1
        for a, b in set(list(zip(c[:-1].tolist(), c[1:].tolist()))[:5]): trans[a, b] += 1
        for h in set(int(h) % 24 for h in t[:6, 2]): hour[h] += 1
    sig = TP.sigma_for(eps, delta, 1) * np.sqrt(13)
    nz = lambda a: np.maximum(a + rng.normal(0, sig, a.shape) - sig, 0)
    start, trans, length, hour = nz(start), nz(trans), nz(length), nz(hour)
    length[:3] = 0
    norm = lambda a: a / a.sum() if a.sum() > 0 else np.ones_like(a) / a.size
    out = []
    for _ in range(n_out):
        L = rng.choice(13, p=norm(length)); c = rng.choice(S, p=norm(start)); cs = [c]
        for _ in range(L - 1):
            c = rng.choice(S, p=norm(trans[c])) if trans[c].sum() > 0 else c; cs.append(c)
        cs = np.array(cs); w = 2 * BOX / G
        xy = np.c_[cs // G, cs % G] * w - BOX + rng.uniform(0, w, (L, 2))
        hs = np.sort(rng.choice(24, size=L, p=norm(hour)) + rng.uniform(0, 1, L))
        out.append(np.c_[xy, hs])
    return out
