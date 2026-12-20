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
