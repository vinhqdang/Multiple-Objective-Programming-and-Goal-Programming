"""Regime incidence of the reported two-goal central-bank fits (rank condition of Proposition 5): each bank is
refitted exactly as for the reported estimates (default search, best of seeds 0-1 for the exploratory banks and
0-2 for the confirmatory banks) and the periods are counted in which, at the fitted decision, only goal 1
(inflation), only goal 2 (growth gap), both or neither lie outside their bands.
Writes results/cb_regimes_full.csv."""
import sys, warnings; sys.path.insert(0, "code"); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import migp_quad as Q
from multiprocessing import Pool
from bootstrap_cb import data, CONF
from inverse_interval_gp_cb import WINDOWS

def job(a):
    cc, q0, q1, seeds = a; X, D = data(cc, q0, q1); h = None
    for s in seeds:
        r = Q.fit_hybrid(X, D, seed=s)
        if h is None or r["loss"] < h["loss"]: h = r
    al, tau, b = np.asarray(h["alpha"]), np.asarray(h["tau"]), np.asarray(h["b"])
    Dh = Q.forward_batch(X, al, tau, b, np.asarray(h["omega_p"]), np.asarray(h["omega_m"]))
    g = al * X - Dh[:, None] - al * tau
    out = np.abs(g) > al * b + 1e-9
    row = dict(country=cc, T=len(D), loss=h["loss"], tau1=tau[0], b1=b[0], alpha1=al[0], alpha2=al[1],
               only1=int((out[:, 0] & ~out[:, 1]).sum()), only2=int((~out[:, 0] & out[:, 1]).sum()),
               both=int(out.all(1).sum()), none=int((~out).all(1).sum()), zero_decisions=int((np.abs(Dh) < 1e-9).sum()))
    print(row, flush=True); return row

if __name__ == "__main__":
    banks = [(cc, pd.Period(s, "M").asfreq("Q"), pd.Period(e, "M").asfreq("Q"), (0, 1)) for cc, s, e, t, _ in WINDOWS]
    banks += [(cc, pd.Period(s, "Q"), pd.Period(e, "Q"), (0, 1, 2)) for cc, s, e, t in CONF]
    with Pool(4) as p: rows = p.map(job, banks, chunksize=1)
    pd.DataFrame(rows).round(4).to_csv("results/cb_regimes_full.csv", index=False)
