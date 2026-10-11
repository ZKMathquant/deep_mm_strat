"""Discord notifications through channel webhooks. Webhook URLs are SECRETS (anyone holding one can post): they are read from env / Kaggle / Colab secrets and never printed.
Channels: orders (orders + fills), pnl (heartbeats + end-of-window summary + plots), alerts (kill switch, errors, skipped sessions). Any channel without its own URL falls back to DISCORD_WEBHOOK_URL.
Batched (<=1 message per cycle) and rate-limit aware (HTTP 429 retry_after)."""
import json, os, time
import requests

class Notifier:
    def __init__(self, urls, name="mm-statmech", timeout=15, max_retries=4):
        self.urls = {k: v for k, v in urls.items() if v}; self.name, self.timeout, self.max_retries = name, timeout, max_retries
        self.buf = []; self.sent = 0; self.failed = 0
    @classmethod
    def from_env(cls, resolver=None, **kw):
        get = resolver or (lambda n: os.environ.get(n, ""))
        g = lambda n: (get(n) or "") if not isinstance(get(n), tuple) else get(n)[0]
        urls = dict(default=g("DISCORD_WEBHOOK_URL"), orders=g("DISCORD_WEBHOOK_ORDERS"), pnl=g("DISCORD_WEBHOOK_PNL"), alerts=g("DISCORD_WEBHOOK_ALERTS"))
        return cls(urls, **kw) if any(urls.values()) else None
    def _url(self, ch): return self.urls.get(ch) or self.urls.get("default") or next(iter(self.urls.values()), None)
    def _post(self, ch, payload, files=None):
        url = self._url(ch)
        if not url: return False
        payload = dict(payload); payload.setdefault("username", self.name); payload.setdefault("allowed_mentions", {"parse": []})
        for attempt in range(self.max_retries):
            try:
                if files: r = requests.post(url, data={"payload_json": json.dumps(payload)}, files={f"files[{i}]": (n, b, "image/png" if n.endswith(".png") else "text/plain") for i, (n, b) in enumerate(files)}, timeout=self.timeout)
                else: r = requests.post(url, json=payload, timeout=self.timeout)
                if r.status_code in (200, 204): self.sent += 1; return True
                if r.status_code == 429:
                    try: wait = float(r.json().get("retry_after", 1.0))
                    except Exception: wait = 1.0
                    time.sleep(min(wait, 30)); continue
                if r.status_code >= 500: time.sleep(min(2 ** attempt, 8)); continue
                self.failed += 1; print(f"[discord] {ch}: HTTP {r.status_code} (not retrying)"); return False
            except Exception as e:
                time.sleep(min(2 ** attempt, 8)); last = type(e).__name__
        self.failed += 1; print(f"[discord] {ch}: failed after {self.max_retries} attempts"); return False
    @staticmethod
    def _chunks(lines, limit=1800):
        out, cur = [], ""
        for ln in lines:
            ln = ln[:300]
            if len(cur) + len(ln) + 1 > limit: out.append(cur); cur = ""
            cur += ln + "\n"
        if cur: out.append(cur)
        return out
    def queue(self, line): self.buf.append(line)
    def flush(self, ch="orders"):
        if not self.buf: return
        for c in self._chunks(self.buf): self._post(ch, {"content": f"```\n{c}```"})
        self.buf = []
    def alert(self, text, level="warn"):
        self._post("alerts", {"embeds": [{"title": {"warn": "Warning", "error": "ERROR", "info": "Info"}.get(level, level), "description": str(text)[:3500], "color": {"warn": 0xF1C40F, "error": 0xE74C3C, "info": 0x3498DB}.get(level, 0x95A5A6)}]})
    def start(self, info):
        d = "\n".join(f"**{k}**: {v}" for k, v in info.items()); self._post("pnl", {"embeds": [{"title": "Trading window started", "description": d[:3500], "color": 0x3498DB}]})
    def heartbeat(self, s):
        c = 0x2ECC71 if s["ret_bps"] >= 0 else 0xE74C3C
        self._post("pnl", {"embeds": [{"title": f"PnL update  {s['elapsed_min']:.0f} min", "color": c, "fields": [
            {"name": "equity", "value": f"{s['equity']:,.2f} ({s['ret_bps']:+.2f} bps)", "inline": True}, {"name": "orders / fills", "value": f"{s['n_orders']} / {s['n_fills']}", "inline": True},
            {"name": "open positions", "value": (", ".join(f"{k} {v:+.0f}" for k, v in s["positions"].items()) or "flat")[:900], "inline": False}]}]})
    def final(self, s, table_text="", files=None):
        c = 0x2ECC71 if s["ret_bps"] >= 0 else 0xE74C3C
        fields = [{"name": "equity", "value": f"{s['equity_start']:,.2f} -> {s['equity_end']:,.2f}", "inline": True}, {"name": "window PnL", "value": f"{s['equity_end']-s['equity_start']:+,.2f} ({s['ret_bps']:+.2f} bps)", "inline": True},
                  {"name": "max drawdown", "value": f"{s.get('max_dd_bps', 0):.2f} bps", "inline": True}, {"name": "orders / fills", "value": f"{s['n_orders']} / {s.get('n_fills', 0)}", "inline": True},
                  {"name": "avg slippage vs decision mid", "value": f"{s['avg_slippage_bps']:+.2f} bps" if s.get("avg_slippage_bps") is not None else "n/a", "inline": True}, {"name": "fees", "value": f"{s.get('fees', 0):.2f}", "inline": True}]
        d = (f"```\n{table_text[:1500]}```" if table_text else "") + ("\n" + s["note"] if s.get("note") else "")
        files = [(os.path.basename(p), open(p, "rb").read()) for p in (files or []) if os.path.exists(p) and os.path.getsize(p) < 7_000_000][:6]
        self._post("pnl", {"embeds": [{"title": f"Trading window finished: {s.get('tag', '')} [{s.get('variant', '')}]", "description": d, "color": c, "fields": fields}]}, files=files or None)
