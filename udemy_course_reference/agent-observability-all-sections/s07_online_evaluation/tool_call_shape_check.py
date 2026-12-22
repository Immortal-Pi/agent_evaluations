"""7.5: look at the SHAPE of the tool calls, not the text. Flags: a tool outside the registry, more than 4 tool calls in a run,
or a URL inside tool args. NOTE: labkit does not simulate a real prompt injection; the shapes flagged here are the seeded
hallucinated-tool and loop faults. The check is what you would run on real traces."""
import re
from labkit import make_runs, TOOLS

runs = make_runs(400, seed=7, inject={"halluc": 0.03, "loop": 0.03})


def shape(r):
    t = [s["attrs"] for s in r["spans"] if s["name"].startswith("tool.")]
    why = []
    if any(a["tool.name"] not in TOOLS for a in t): why.append("unregistered tool")
    if len(t) > 4: why.append(f"{len(t)} tool calls")
    if any(re.search(r"https?://", a["tool.args"]) for a in t): why.append("url in args")
    return why


hits = [(r["run_id"], shape(r)) for r in runs if shape(r)]
print(f"flagged {len(hits)} of {len(runs)}; seeded: {sum(bool({'halluc','loop'} & set(r['faults'])) for r in runs)}")
for h in hits[:3]:
    print(" ", *h)
