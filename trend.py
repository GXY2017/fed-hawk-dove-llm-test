# -*- coding: utf-8 -*-
"""Local-level state-space model with group fixed effects for irregularly timed observations.

    y_i = mu(t_i) + alpha[group_i] + e_i,   e_i ~ N(0, sigma^2)
    mu(t + d) = mu(t) + eta,                eta ~ N(0, q * d)        (d in days; a random walk in continuous time)
                                                                     (t may also be a period index: then mu moves once per period)
    sum over observations of alpha[group_i] = 0                      (so mu is the level for the sample's own mix of groups)

mu is a latent (unobserved) state: here the stance common to all speakers; alpha is each speaker's fixed offset.
sigma and q are estimated by maximum likelihood (Kalman filter, approximately diffuse start); the path of mu and its
variance come from the Rauch-Tung-Striebel smoother. The band is conditional on the estimated sigma and q, so it
understates the uncertainty. Needs numpy and scipy.
"""
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2


def _design(g):
    names, counts = np.unique(g, return_counts=True)
    ref = int(np.argmax(counts))                      # the largest group carries the sum-to-zero constraint
    free = [k for k in range(len(names)) if k != ref]
    col = {k: j + 1 for j, k in enumerate(free)}
    idx = {n: k for k, n in enumerate(names)}
    h = np.zeros((len(g), len(names)))
    h[:, 0] = 1.0
    for i, name in enumerate(g):
        k = idx[name]
        if k == ref:
            for kk in free:
                h[i, col[kk]] = -counts[kk] / counts[ref]
        else:
            h[i, col[k]] = 1.0
    return names, counts, ref, free, col, h


def _filter(t, y, h, sig2, q, kappa, keep=False, grid=None):
    """Kalman filter over the observations (and, when keep is set, over extra grid times that carry no observation)."""
    n_state = h.shape[1]
    x = np.zeros(n_state)
    x[0] = y.mean()
    p = np.eye(n_state) * kappa
    nodes = [(tt, i) for i, tt in enumerate(t)] + ([(tt, -1) for tt in grid] if grid is not None else [])
    nodes.sort(key=lambda z: (z[0], z[1] < 0))
    ll, last, out = 0.0, nodes[0][0], []
    for tt, i in nodes:
        p = p.copy()
        p[0, 0] += q * (tt - last)
        last = tt
        xp, pp = x.copy(), p.copy()
        if i >= 0:
            hi = h[i]
            ph = p @ hi
            f = hi @ ph + sig2
            v = y[i] - hi @ x
            x = x + ph * (v / f)
            p = p - np.outer(ph, ph) / f
            p = (p + p.T) / 2
            ll -= 0.5 * (np.log(2 * np.pi * f) + v * v / f)
        if keep:
            out.append((tt, i, xp, pp, x.copy(), p.copy()))
    return ll, out


def fit(t, y, g, grid_step=7.0):
    """t: times in days, y: values, g: group labels (same length). Returns the smoothed latent level on a grid and the estimates."""
    t, y, g = np.asarray(t, float), np.asarray(y, float), np.asarray(g)
    order = np.argsort(t, kind="stable")
    t, y, g = t[order], y[order], g[order]
    names, counts, ref, free, col, h = _design(g)
    kappa = 1e4 * max(y.var(), 1e-6)
    span = max(t[-1] - t[0], 1.0)

    def nll(theta):
        return -_filter(t, y, h, np.exp(theta[0]), np.exp(theta[1]), kappa)[0]

    best = None
    for s0 in (0.3, 0.6, 1.0):
        for q0 in (0.01, 0.1, 1.0):       # share of the sample variance gained by the random walk over the whole span
            r = minimize(nll, [np.log(y.var() * s0), np.log(y.var() * q0 / span)], method="Nelder-Mead",
                         options={"xatol": 1e-4, "fatol": 1e-6, "maxiter": 2000})
            if best is None or r.fun < best.fun:
                best = r
    sig2, q = float(np.exp(best.x[0])), float(np.exp(best.x[1]))
    flat = minimize(lambda th: -_filter(t, y, h, np.exp(th[0]), 0.0, kappa)[0], [np.log(y.var())], method="Nelder-Mead")
    lr = max(0.0, 2 * (flat.fun - best.fun))          # constant level (q = 0) against a moving level; q = 0 is on the boundary
    grid = np.arange(t[0], t[-1] + grid_step, grid_step)
    _, f = _filter(t, y, h, sig2, q, kappa, keep=True, grid=grid)
    xs, ps = [None] * len(f), [None] * len(f)
    xs[-1], ps[-1] = f[-1][4], f[-1][5]
    for n in range(len(f) - 2, -1, -1):               # Rauch-Tung-Striebel, transition matrix = identity
        c = f[n][5] @ np.linalg.pinv(f[n + 1][3])
        xs[n] = f[n][4] + c @ (xs[n + 1] - f[n + 1][2])
        ps[n] = f[n][5] + c @ (ps[n + 1] - f[n + 1][3]) @ c.T
    at = [n for n in range(len(f)) if f[n][1] < 0]
    a_mean, a_cov = xs[-1][1:], ps[-1][1:, 1:]        # the offsets are constant states: any smoothed time gives the same answer
    w = np.array([-counts[k] / counts[ref] for k in free])
    effects = {}
    for k, name in enumerate(names):
        if k == ref:
            m, v = float(w @ a_mean), float(w @ a_cov @ w)
        else:
            j = col[k] - 1
            m, v = float(a_mean[j]), float(a_cov[j, j])
        effects[str(name)] = (m, max(v, 0.0) ** 0.5, int(counts[k]))
    return {"t": np.array([f[n][0] for n in at]), "mu": np.array([xs[n][0] for n in at]),
            "sd": np.array([max(ps[n][0, 0], 0.0) ** 0.5 for n in at]), "sigma": sig2 ** 0.5, "q_year_sd": (q * 365.25) ** 0.5,
            "q_step_sd": q ** 0.5, "loglik": -float(best.fun),
            "lr": lr, "p_flat": 0.5 * float(chi2.sf(lr, 1)), "effects": effects, "n": len(y), "groups": len(names)}
