"""Cost-aware meta-controller over a pool of experts (ridge/GBM/deep/RL policies, gate-masked specialists, cash). Operates on blocks of B steps; Hedge on block payoffs (standalone, drift-neutral, net of
each expert's own costs) with optional fixed-share; the realised meta PnL pays the cost of every position change of the COMBINED position path (so switching costs are real).
Regret bounds (Hedge + blocking, Merhav et al. 2002; fixed share, Herbster-Warmuth 1998; specialists, Freund et al. 1997) are composed in docs/THEORY.md; no new rates are claimed."""
import numpy as np

def neutral_pay(pos, r, cr, lat=1):
    """Drift-neutral net payoff per step of a TARGET position path (decision t -> held from t+1+lat), identical to mmlab.lab.backtest()['neutral']."""
    n = len(pos); h = np.zeros(n); k = 1 + lat; h[k:] = np.asarray(pos, float)[: n - k]; d = np.abs(np.diff(h, prepend=0.0)); return h * (r - r.mean()) - d * cr

def run_meta(pos, r, cr, B=120, alpha=0.0, sample=False, seed=0, lat=1, eta_scale=1.0, lazy_margin=None):
    """pos: dict name -> target positions (T,). Returns dict(tgt, pay, w_hist, names). Non-anticipating: block b's weights use payoffs of blocks < b only."""
    names = list(pos); E = len(names); P = np.vstack([np.asarray(pos[k], float) for k in names]); T = P.shape[1]; pay = np.vstack([neutral_pay(P[i], r, cr, lat) for i in range(E)])
    nb = int(np.ceil(T / B)); w = np.full(E, 1.0 / E); tgt = np.zeros(T); rng = np.random.default_rng(seed); scale = 1e-9; hist = []; cum = np.zeros(E); cur = None
    for b in range(nb):
        lo, hi = b * B, min(T, (b + 1) * B); hist.append(w.copy())
        if lazy_margin is not None:                                         # follow-the-lazy-leader: switch only if the leader beats the incumbent by lazy_margin * scale
            lead = int(np.argmax(cum)); cur = lead if (cur is None or cum[lead] > cum[cur] + lazy_margin * max(scale, 1e-9)) else cur; tgt[lo:hi] = P[cur, lo:hi]
        elif sample:
            j = rng.choice(E, p=w); tgt[lo:hi] = P[j, lo:hi]
        else: tgt[lo:hi] = (w[:, None] * P[:, lo:hi]).sum(0)
        u = pay[:, lo:hi].sum(1); cum += u; scale = max(scale, float(np.abs(u).max())); eta = eta_scale * np.sqrt(2.0 * np.log(max(E, 2)) / (b + 1)) / scale
        w = w * np.exp(eta * (u - u.max())); w /= w.sum()
        if alpha > 0: w = (1 - alpha) * w + alpha / E
    return dict(tgt=tgt, pay=neutral_pay(tgt, r, cr, lat), names=names, w_hist=np.array(hist), expert_pay=pay)

def regret_bound(T, B, E, payoff_bound, switch_cost):
    """Blocked-Hedge bound (expected, vs best fixed expert):  Pi*sqrt(2 T B ln E) + 2 c T / B   (per-step payoff <= Pi, unit position change cost c)."""
    return payoff_bound * np.sqrt(2.0 * T * B * np.log(max(E, 2))) + 2.0 * switch_cost * T / B

def best_block_length(T, E, payoff_bound, switch_cost):
    Bs = np.arange(10, max(11, T // 4), 5); v = [regret_bound(T, b, E, payoff_bound, switch_cost) for b in Bs]; return int(Bs[int(np.argmin(v))])
