"""Print one run as an indented tree: name, duration, status, and the attributes that matter."""
import sys
KEYS = ("tool.ok", "tool.error", "tool.truncated", "gen_ai.usage.total_tokens", "gen_ai.cost.usd", "run.user")


def show(run):
    kids = {}
    for s in run["spans"]:
        kids.setdefault(s["parent_id"], []).append(s)

    def walk(pid, depth):
        for s in kids.get(pid, []):
            extra = " ".join(f"{k.split('.')[-1]}={s['attrs'][k]}" for k in KEYS if k in s["attrs"])
            print(f"{'  ' * depth}{s['name']:<22} {s['dur_ms']:>9.1f} ms  {s['status']:<5} {extra}")
            walk(s["span_id"], depth + 1)
    print(f"run {run['run_id']} answer={run['answer']!r}")
    walk(None, 0)
