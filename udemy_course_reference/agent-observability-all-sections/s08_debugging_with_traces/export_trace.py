"""8.5: export a trace for a bug report: a summary, redacted on the way OUT, printing what was removed."""
import json, re
from labkit import make_runs

run = make_runs(1, seed=5)[0]
RE = {"email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "account": re.compile(r"\bACCT-\d{4,}\b")}
raw = json.dumps(run, indent=1)
summary = [{k: s[k] for k in ("name", "dur_ms", "status")} | {"attrs": {a: v for a, v in s["attrs"].items() if a.startswith(("tool.", "run."))}} for s in run["spans"]]
out = json.dumps({"run_id": run["run_id"], "answer": run["answer"], "spans": summary}, indent=1)
removed = {}
for k, rx in RE.items():
    removed[k] = len(rx.findall(out)); out = rx.sub(f"<{k}>", out)
print(f"raw dump {len(raw):,} bytes -> redacted summary {len(out):,} bytes; removed {removed}")
print("kept doc ids and span names: they are the vocabulary of the bug")
