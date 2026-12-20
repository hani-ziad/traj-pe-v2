"""Seventh revision wrapper (LDPTrace code unchanged): main.py fixes np.random.seed(2022) and random.seed(2022),
so every run on the same input gives the same release. This wrapper makes both calls use LDP_SEED instead."""
import os, sys, runpy, random, numpy as np
S = int(os.environ["LDP_SEED"]); _ns, _rs = np.random.seed, random.seed
np.random.seed = lambda *a, **k: _ns(S); random.seed = lambda *a, **k: _rs(S)
sys.argv = ["main.py"] + sys.argv[1:]
runpy.run_path("main.py", run_name="__main__")
