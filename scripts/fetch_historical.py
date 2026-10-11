"""Download free historical data from Binance Vision into data/historical and build datasets (bookTicker = real tick-level L1 history; klines1s = 1-second bars with taker flow)."""
import _boot, argparse, datetime as dt, pickle, gzip, os
import mmlab.data_historical as H
ap = argparse.ArgumentParser(); ap.add_argument("--symbols", default="BTCUSDT,ETHUSDT"); ap.add_argument("--kind", choices=["bookTicker", "klines1s"], default="klines1s"); ap.add_argument("--days", type=int, default=7)
ap.add_argument("--end", default=None, help="last date YYYY-MM-DD (default: 3 days ago, files appear with a lag)"); ap.add_argument("--out", default="data/historical"); a = ap.parse_args()
end = dt.date.fromisoformat(a.end) if a.end else dt.date.today() - dt.timedelta(days=3); dates = [(end - dt.timedelta(days=i)).isoformat() for i in range(a.days)]; n = 0
for s in a.symbols.split(","):
    ds = H.fetch(s, dates, a.kind, cache_dir=os.path.join(a.out, "raw"))
    for d in ds: pickle.dump(d, gzip.open(os.path.join(a.out, d.attrs["name"] + ".pkl.gz"), "wb")); n += 1
print("datasets built:", n)
