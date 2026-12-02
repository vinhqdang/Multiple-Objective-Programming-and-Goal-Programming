"""Monte Carlo check of the asymptotic distribution of the exact one-goal estimator (Theorem on asymptotic normality).
Design: i.i.d. x ~ N(2, 1), alpha = 1 known, e- = 1.5, e+ = 2.5 (tau = 2, b = 0.5), omega+ = 0.4, omega- = 0.3,
Laplace errors with scale s = 0.1, independent of x, so 1/(2 f(0)) = s. With alpha fixed the gradient of the policy has
one nonzero coordinate per regime, the information matrix is diagonal and the asymptotic standard deviations are
    sd(e+) = s / sqrt(T p_ur), sd(omega+) = s / sqrt(T p_us), sd(e-) = s / sqrt(T p_lr), sd(omega-) = s / sqrt(T p_ls),
    sd(tau) = (s / 2) sqrt((1/p_ur + 1/p_lr) / T),
where p_ur, p_us, p_lr, p_ls are the probabilities of the upper ramp, upper saturation, lower ramp and lower saturation.
Writes results/asymptotic_check_reps.csv (one row per replication) and results/asymptotic_check.csv (summary:
Monte Carlo sd, asymptotic sd, their ratio, and the coverage of the oracle normal 90% interval)."""
import sys; sys.path.insert(0, "code")
import numpy as np, pandas as pd, exact_k1 as X
from multiprocessing import Pool
from scipy.stats import norm

EP, EM, WP, WM, S = 2.5, 1.5, 0.4, 0.3, 0.1
P = dict(e_p=norm.cdf(EP + WP - 2) - norm.cdf(EP - 2), om_p=1 - norm.cdf(EP + WP - 2),
         e_m=norm.cdf(EM - 2) - norm.cdf(EM - WM - 2), om_m=norm.cdf(EM - WM - 2))
TRUE = dict(e_p=EP, om_p=WP, e_m=EM, om_m=WM, tau=2.0)

def job(a):
    T, i = a; rng = np.random.default_rng(7_000_000 + 1000 * T + i)
    x = rng.normal(2, 1, T); D = X.h(x, 1.0, EP, EM, WP, WM) + rng.laplace(0, S, T)
    r = X.solve_fixed_alpha_sweep(x, D, 1.0)
    return dict(T=T, rep=i, e_p=r["e_p"], om_p=r["om_p"], e_m=r["e_m"], om_m=r["om_m"], tau=r["tau"])

if __name__ == "__main__":
    jobs = [(T, i) for T, n in ((100, 400), (200, 400), (400, 200)) for i in range(n)]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as pool: rows = pool.map(job, jobs, chunksize=4)
    d = pd.DataFrame(rows); d.to_csv("results/asymptotic_check_reps.csv", index=False)
    out = []
    for T, g in d.groupby("T"):
        for k in ("e_p", "om_p", "e_m", "om_m", "tau"):
            asd = S / np.sqrt(T * P[k]) if k != "tau" else S / 2 * np.sqrt((1 / P["e_p"] + 1 / P["e_m"]) / T)
            err = g[k] - TRUE[k]
            out.append(dict(T=T, param=k, n=len(g), mc_sd=err.std(), mc_bias=err.mean(), asy_sd=asd, ratio=err.std() / asd,
                            cover90=(err.abs() <= 1.645 * asd).mean()))
    o = pd.DataFrame(out).round(4); o.to_csv("results/asymptotic_check.csv", index=False); print(o.to_string())
