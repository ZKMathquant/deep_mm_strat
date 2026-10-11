"""Offline RL leg, fixed: linear fitted-Q iteration over (score, calm-prob, spread) x position with exact proportional-cost rewards.
Why the old tabular Q collapsed: ~700 states trained on ~100 validation steps (and on drifting returns) -> noise-fitted 'always long'. Fixes: (i) train on the FIT block with a
6-feature linear Q (ridge), (ii) drift-neutral reward, (iii) the policy is DEPLOYED only if its cross-validated lower confidence bound on the validation block is positive, else flat."""
import numpy as np

class FQIPolicy:
    ACTIONS = np.array([-1.0, 0.0, 1.0])
    def __init__(self, gamma=0.9, iters=10, alpha=50.0): self.gamma, self.iters, self.alpha, self.deployed = gamma, iters, alpha, True
    def _phi(self, score, pcalm, spr_rel):
        s = np.clip(np.nan_to_num(score) / self.s_sd, -5, 5); pc = np.nan_to_num(pcalm); sp = np.log(np.maximum(np.nan_to_num(spr_rel, nan=1.0), 0.2))
        return np.column_stack([np.ones_like(s), s, np.abs(s), s * pc, pc, sp])
    def fit(self, series):
        allscore = np.concatenate([x["score"] for x in series]); self.s_sd = float(np.nanstd(allscore)) + 1e-9
        P, P1, RN, CR = [], [], [], []
        for x in series:
            F = self._phi(x["score"], x["pcalm"], x["spr_rel"]); P.append(F[:-1]); P1.append(F[1:]); RN.append(x["r_next"][:-1]); CR.append(x["cost_rate"][:-1])
        P, P1, RN, CR = np.vstack(P), np.vstack(P1), np.concatenate(RN), np.concatenate(CR); n, d = P.shape; A = self.ACTIONS
        R = np.zeros((n, 3, 3))
        for pi in range(3):
            for ai in range(3): R[:, pi, ai] = 1e4 * (A[ai] * RN - abs(A[ai] - A[pi]) * CR)
        Ginv = np.linalg.inv(P.T @ P + self.alpha * np.eye(d)); W = np.zeros((d, 9))
        for _ in range(self.iters):
            vnext = (P1 @ W).reshape(n, 3, 3).max(axis=2); T = R + self.gamma * vnext[:, None, :]; W = Ginv @ (P.T @ T.reshape(n, 9))
        self.W = W; return self
    def act(self, score, pcalm, spr_rel):
        n = len(score)
        if not self.deployed: return np.zeros(n)
        Q = (self._phi(score, pcalm, spr_rel) @ self.W).reshape(n, 3, 3); out = np.zeros(n); pos = 1
        for t in range(n): a = int(np.argmax(Q[t, pos])); out[t] = self.ACTIONS[a]; pos = a
        return out
