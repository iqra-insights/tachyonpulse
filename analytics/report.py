"""Module 11: JSON + HTML report generator (all dynamic text is HTML-escaped)."""
import html
import time


def build_report(evidence: dict, latency: dict | None = None, regression: list | None = None,
                 meta: dict | None = None) -> dict:
    return {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "meta": meta or {},
            "evidence": evidence, "latency": latency or {}, "regression": (regression or [])[:10]}


def render_html(report: dict) -> str:
    e = html.escape
    rows = "".join(
        f"<tr><td>{e(s['function'])}</td><td>{s['score']}</td><td>{e(s['confidence'])}</td>"
        f"<td>{e('; '.join(s['reasons']))}</td></tr>"
        for s in report["evidence"].get("suspects", [])[:10])
    reg = "".join(
        f"<tr><td>{e(r['function'])}</td><td>{r['before_share']}</td><td>{r['after_share']}</td>"
        f"<td>{r['delta']}</td></tr>" for r in report.get("regression", []))
    lim = "".join(f"<li>{e(x)}</li>" for x in report["evidence"].get("limitations", []))
    lat = "".join(f"<li>{e(k)}: {round(v, 2) if isinstance(v, float) else v}</li>"
                  for k, v in report.get("latency", {}).items())
    meta = "".join(f"<li>{e(str(k))}: {e(str(v))}</li>" for k, v in report.get("meta", {}).items())
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>TachyonPulse report</title>
<style>body{{font-family:system-ui;max-width:960px;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:6px;text-align:left}}
th{{background:#f0f0f0}}</style></head><body>
<h1>TachyonPulse diagnostic report</h1><p>Generated {e(report['generated_at'])}</p>
<h2>Run details</h2><ul>{meta}</ul>
<h2>Suspected bottlenecks (correlation, not proof of cause)</h2>
<table><tr><th>Function</th><th>Score</th><th>Confidence</th><th>Evidence</th></tr>{rows}</table>
<h2>Latency</h2><ul>{lat}</ul>
<h2>Regression vs baseline</h2>
<table><tr><th>Function</th><th>Before</th><th>After</th><th>Delta</th></tr>{reg}</table>
<h2>Limitations</h2><ul>{lim}</ul></body></html>"""
