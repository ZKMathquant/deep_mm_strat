"""Closed-form theory for thresholded, gated trading under costs (stylised i.i.d. model) + power/detectability formulas.  See docs/THEORY.md for statements and proofs.
Model: step return r = beta_k z + sigma_k eps with z ~ N(0,1) (standardised score), regime k with prob w_k; gate g_k = P(G=1 | k); cost c_k per unit turnover in regime k;
policy a = sign(z) 1{|z|>theta} G, no holding (i.i.d. steps)."""
import numpy as np
from scipy.stats import norm

def p_trade(theta): return 2.0 * norm.sf(theta)                    # P(|z| > theta)
def m_theta(theta): return 2.0 * norm.pdf(theta)                    # E[|z| 1{|z|>theta}]
def mills(theta): return norm.pdf(theta) / norm.sf(theta)           # lambda(theta) = E[|z| | |z|>theta]

def _arr(*xs): return [np.atleast_1d(np.asarray(x, float)) for x in xs]

def gross_per_step(beta, w, g, theta):
    beta, w, g = _arr(beta, w, g); return float(m_theta(theta) * np.sum(w * g * beta))

def cost_per_step(c, w, g, theta):
    c, w, g = _arr(c, w, g); q = p_trade(theta) * g; qbar = float(np.sum(w * q)); return float(np.sum(w * c * (q + qbar - q * qbar)))

def net_per_step(beta, c, w, g, theta): return gross_per_step(beta, w, g, theta) - cost_per_step(c, w, g, theta)

def cov_w(w, a, b):
    w, a, b = _arr(w, a, b); return float(np.sum(w * a * b) - np.sum(w * a) * np.sum(w * b))

def decomposition(beta, c, w, g, theta):
    """Theorem 1: Net(G) - Net(random abstention at equal coverage) = m(theta) Cov_w(g,beta) - (1 - p kappa) p Cov_w(g,c)."""
    beta, c, w, g = _arr(beta, c, w, g); kappa = float(np.sum(w * g)); p = float(p_trade(theta)); gr = np.full_like(g, kappa)
    sel = m_theta(theta) * cov_w(w, g, beta); cost_av = -(1 - p * kappa) * p * cov_w(w, g, c)
    direct = net_per_step(beta, c, w, g, theta) - net_per_step(beta, c, w, gr, theta)
    return dict(selection=float(sel), cost_avoidance=float(cost_av), total_closed_form=float(sel + cost_av), total_direct=float(direct), coverage=kappa)

def net_per_trade(rho, sigma_h, c_rt, theta): return rho * sigma_h * mills(theta) - c_rt
def breakeven_ic(c_rt, sigma_h, theta): return c_rt / (sigma_h * mills(theta))
def profit_rate(rho, sigma_h, c_rt, theta, H): return p_trade(theta) * net_per_trade(rho, sigma_h, c_rt, theta) / H

def best_theta(rho, sigma_h, c_rt, H, grid=None):
    grid = np.linspace(0.0, 4.0, 161) if grid is None else grid; v = np.array([profit_rate(rho, sigma_h, c_rt, t, H) for t in grid]); i = int(np.argmax(v)); return float(grid[i]), float(v[i])

def trades_needed(rho, sigma_h, c_rt, theta, alpha=0.05, power=0.8):
    """Number of trades for a one-sided t-test on mean net PnL per trade (per-trade sd <= sigma_h)."""
    margin = rho * mills(theta) - c_rt / sigma_h
    if margin <= 0: return np.inf
    return float(((norm.isf(alpha) + norm.ppf(power)) / margin) ** 2)

def steps_needed(rho, sigma_h, c_rt, H, alpha=0.05, power=0.8, grid=None):
    """Data length (grid steps) to certify positive net PnL, minimised over theta:  T* = min_theta H n(theta) / p(theta)."""
    grid = np.linspace(0.0, 3.5, 141) if grid is None else grid; best = (np.inf, np.nan)
    for t in grid:
        n = trades_needed(rho, sigma_h, c_rt, t, alpha, power)
        if np.isfinite(n): T = H * n / p_trade(t); best = min(best, (T, float(t)))
    return best

def mde(sd_per_step, n_eff, alpha=0.05, power=0.8): return float((norm.isf(alpha / 2) + norm.ppf(power)) * sd_per_step / np.sqrt(n_eff))
def n_required(effect, sd_per_step, alpha=0.05, power=0.8): return float(((norm.isf(alpha / 2) + norm.ppf(power)) * sd_per_step / effect) ** 2)
def effective_n(n, acf):
    """n / (1 + 2 sum_k acf_k): block-dependence correction for the paired PnL difference."""
    return float(n / max(1.0 + 2.0 * np.sum(np.clip(acf, 0, None)), 1.0))

def simulate(beta, c, w, g, theta, n=2_000_000, sigma=None, seed=0):
    """Monte-Carlo of the stylised model (used by the tests to validate the closed forms)."""
    r = np.random.default_rng(seed); beta, c, w, g = _arr(beta, c, w, g); sigma = np.ones_like(beta) if sigma is None else np.atleast_1d(sigma)
    k = r.choice(len(w), size=n, p=w / w.sum()); z = r.standard_normal(n); G = (r.random(n) < g[k]).astype(float); ret = beta[k] * z + sigma[k] * r.standard_normal(n)
    a = np.sign(z) * (np.abs(z) > theta) * G; da = np.abs(np.diff(a, prepend=0.0)); return float(np.mean(a * ret)), float(np.mean(c[k] * da))
