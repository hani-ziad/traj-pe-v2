# Traj-PE v2 wrapper only (PrivTrace code unchanged). (1) restores numpy aliases; (2) PT_L1 fixes the level-1 grid to
# PT_L1 x PT_L1; (3) the study area is the PUBLIC box +-30 km given to every method (PrivTrace otherwise takes the
# min/max of the private points, which is not private); (4) the number of output trajectories comes from the command
# line (--trajectory_number_to_generate), set by the caller from the same noisy count Traj-PE uses.
import numpy as np, runpy, os
for n, t in (("int", int), ("float", float), ("bool", bool), ("object", object)):
    if not hasattr(np, n): setattr(np, n, t)
import discretization.divide as D, discretization.grid as GR
_orig = D.Divide.level1_divide_parameter
def patched(self, total_density, trajectory_number, border2):
    top, bot, lef, rig = border2[0], border2[1], border2[2], border2[3]
    k = int(os.environ.get("PT_L1", "0"))
    if k:
        r = np.array([k, k, (rig - lef) / k, (top - bot) / k])
    else:
        try: r = _orig(self, total_density, trajectory_number, border2)
        except AssertionError:      # PrivTrace's own rule asks for no split (small data): use the smallest split, 2 x 2
            r = np.array([2, 2, (rig - lef) / 2, (top - bot) / 2])
    open("l1_used.txt", "w").write(str(int(r[0])))
    return r
D.Divide.level1_divide_parameter = patched
B = float(os.environ.get("PT_BOX", "30"))
for name in dir(GR):
    obj = getattr(GR, name)
    if isinstance(obj, type) and hasattr(obj, "border") and hasattr(obj, "give_border"):
        def border(self, trajectory_set1, _B=B):
            self.give_border(np.array([_B + 1e-6, -_B - 1e-6, -_B - 1e-6, _B + 1e-6]), direction1='all')
        obj.border = border
runpy.run_path("main.py", run_name="__main__")
