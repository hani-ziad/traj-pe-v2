"""Run DP-STTS (github.com/Etherious72/DP-STTS, unchanged algorithm) on one input set.
usage: python3 dpstts_driver.py SRC_DIR WORK_DIR IN_FILE EPS SEED OUT_FILE
Copies the repository to WORK_DIR, writes its parameter files for our public box (+-30 km, 20 x 20 grid), the whole
day (00:00-23:59) with 60-minute steps, and replaces only the driver block at the bottom of TPM.py so that it runs once
at EPS with a fixed seed. IN_FILE: lines 'x,y,hour;...' (km, local hour). OUT_FILE: same format."""
import sys, os, shutil, subprocess, re, glob
src, work, infile, eps, seed, outfile = sys.argv[1:7]
if os.path.exists(work): shutil.rmtree(work)
shutil.copytree(src, work, ignore=shutil.ignore_patterns(".git", "__pycache__", "output"))
os.makedirs(f"{work}/data/output", exist_ok=True)
P = f"{work}/data/parameters"
open(f"{P}/boundary.txt", "w").write("-30 30 -30 30")
open(f"{P}/cellSize.txt", "w").write("20 20")
open(f"{P}/time.txt", "w").write("1900-01-01 00:00:00\n1900-01-01 23:59:59")
open(f"{P}/timeStep.txt", "w").write(os.environ.get("STTS_STEP", "60"))
with open(f"{work}/data/raw_data/Original.txt", "w") as f:
    for i, line in enumerate(open(infile)):
        pts = []
        for q in line.strip().split(";"):
            if not q: continue
            x, y, h = map(float, q.split(",")); h = min(max(h, 0), 23.99)
            hh, mm = int(h), int((h - int(h)) * 60); pts.append(f"{x:.4f},{y:.4f},1900-01-01 {hh:02d}:{mm:02d}:00")
        f.write(f"#{i}:\n>0:" + ";".join(pts) + ";\n")
t = open(f"{work}/TPM.py").read(); k = t.index("if __name__ == '__main__':")
t = t[:k] + re.sub(r"for eps in \[[^\]]*\]:", f"for eps in [{float(eps)}]:", t[k:]).replace("random.seed(time.time())", f"random.seed({int(seed)})")
t = t.replace("dataset = 'Porto'", "dataset = 'v2'")
open(f"{work}/TPM.py", "w").write(t)
r = subprocess.run([sys.executable, "TPM.py"], cwd=work, capture_output=True, text=True, timeout=7200, stdin=subprocess.DEVNULL)
fs = [f for f in glob.glob(f"{work}/data/output/v2_*.txt") if "noTime" not in f and "_1.txt" in f]
if r.returncode or not fs: sys.exit("DP-STTS failed: " + (r.stderr or r.stdout)[-600:])
with open(outfile, "w") as o:
    for line in open(fs[0]):
        if not line.startswith(">"): continue
        pts = []
        for q in line[3:].strip().split(";"):
            f = q.split(",")
            if len(f) < 3: continue
            hm = f[2].strip().split(" ")[-1].split(":"); pts.append(f"{float(f[0]):.4f},{float(f[1]):.4f},{int(hm[0]) + int(hm[1]) / 60:.3f}")
        if pts: o.write(";".join(pts) + "\n")
