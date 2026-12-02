"""Run time of the two exact one-goal implementations on the instances of comp_study.py (plus T = 400):
solve_fixed_alpha (direct evaluation, O(T^4)) and solve_fixed_alpha_sweep (breakpoint sweep, O(T^3 log T)).
Writes results/comp_sweep.csv with both times and the absolute difference of the two optimal losses."""
import sys, time; sys.path.insert(0, "code")
import numpy as np, pandas as pd, exact_k1 as X
from comp_study import instance

if __name__ == "__main__":
    rows = []
    for T in (25, 50, 100, 200, 400):
        for i in range(10 if T <= 200 else 3):
            rng = np.random.default_rng(1000 * T + i); x, D = instance(T, rng)
            t0 = time.time(); a = X.solve_fixed_alpha(x, D, 1.0); ta = time.time() - t0
            t0 = time.time(); b = X.solve_fixed_alpha_sweep(x, D, 1.0); tb = time.time() - t0
            rows.append(dict(T=T, inst=i, direct_sec=ta, sweep_sec=tb, loss_diff=abs(a["loss"] - b["loss"]))); print(rows[-1], flush=True)
    d = pd.DataFrame(rows); d.to_csv("results/comp_sweep.csv", index=False)
    print(d.groupby("T").agg(direct=("direct_sec", "median"), sweep=("sweep_sec", "median"), diff=("loss_diff", "max")))
