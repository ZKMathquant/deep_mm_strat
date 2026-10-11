# What would make this AISTATS-publishable (and what would not)

Not publishable as is: "stat-mech regime gate improves trading" — the data say the gate mostly avoids costs, and simpler gates are as good or better.
Publishable direction: **abstention (selective prediction) under transaction costs, with an exact gain decomposition and honest controls.**
1. Theory: for a thresholded policy with regime-dependent SNR and state-dependent costs, derive net gain = selection term (covariance of gate with conditional SNR) − cost term (E[cost | traded]); give conditions under which a physics-state gate beats |score| and spread gates; predict the detection threshold seen in the beta sweep.
2. Method: risk–coverage curves net *and* gross, a random-abstention permutation test (exact null), matched coverage; baselines = spread, confidence, ensemble disagreement, conformal/selective-classification gates.
3. Data: months of accumulated real L2 (collect-lob), several assets/venues, held-out venues and days; LOBSTER equities for tick-size heterogeneity; pre-registered primary test.
4. Shift: evaluate under injected shocks (scenario suite) and report where each gate fails (spoofing, regime break).
5. RL: replace tabular Q with a cost-aware contextual bandit/offline RL with a conservative baseline; report only if it beats threshold rules net of costs.
