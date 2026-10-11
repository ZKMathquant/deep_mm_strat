"""Record real L2 order books (+ aggressor trades) concurrently from Coinbase / Kraken / Binance public endpoints. Run on a schedule to build a real dataset."""
import _boot, argparse, gzip, os, pickle, time
from concurrent.futures import ThreadPoolExecutor
import mmlab.lab as L
ap = argparse.ArgumentParser(); ap.add_argument("--minutes", type=float, default=50); ap.add_argument("--out", default="data/sessions/incoming"); ap.add_argument("--hz", type=float, default=2.0); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); fn = {"coinbase": L.collect_coinbase, "kraken": L.collect_kraken, "binance": L.collect_binance}
tasks = [(v, s) for v, ss in L.CRYPTO_SYMBOLS.items() for s in ss]
import json, requests
PROBES = {"binance": ("https://data-api.binance.vision/api/v3/time", lambda j: j["serverTime"] / 1000.0), "kraken": ("https://api.kraken.com/0/public/Time", lambda j: float(j["result"]["unixtime"])),
          "coinbase": ("https://api.exchange.coinbase.com/time", lambda j: float(j["epoch"]))}
def probe(v, n=5):
    """Clock probe: offset = server_time - local midpoint, best of n by round-trip time (NTP-style). Stored next to each session so lead-lag can be offset-corrected."""
    best = None
    for _ in range(n):
        t0 = time.time()
        try: j = requests.get(PROBES[v][0], timeout=5).json(); t1 = time.time(); off = PROBES[v][1](j) - (t0 + t1) / 2; rtt = t1 - t0
        except Exception: continue
        if best is None or rtt < best[1]: best = (off, rtt)
    return dict(offset_s=best[0], rtt_s=best[1]) if best else dict(offset_s=None, rtt_s=None)
def go(t):
    v, s = t
    try:
        pr0 = probe(v); snaps, trades = fn[v](s, a.minutes, a.hz); pr1 = probe(v); ep = int(time.time()); p = os.path.join(a.out, f"lob_{v}_{s}_{ep}.pkl.gz"); pickle.dump((snaps, trades), gzip.open(p, "wb"))
        json.dump(dict(venue=v, symbol=s, clock_start=pr0, clock_end=pr1, minutes=a.minutes, note="offset = exchange_time - local_time; subtract from local timestamps; trade timestamps are exchange-side"), open(p.replace(".pkl.gz", "_meta.json"), "w")); return t, len(snaps), len(trades), None
    except Exception as e: return t, 0, 0, f"{type(e).__name__}: {e}"
with ThreadPoolExecutor(max_workers=len(tasks)) as ex: res = list(ex.map(go, tasks))
for t, ns, nt, err in res: print(f"{t[0]:9s}{t[1]:9s} snaps={ns:6d} trades={nt:6d} {err or 'ok'}")
if not any(r[1] > 0 for r in res): raise SystemExit("no venue reachable")
