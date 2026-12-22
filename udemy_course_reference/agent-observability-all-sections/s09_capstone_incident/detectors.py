"""One small detector per silent-failure type (section 6). Each takes a run dict from labkit
and returns None (fine) or a short reason string."""
import json
from labkit import TOOLS


def _tools(run):
    return [s for s in run["spans"] if s["name"].startswith("tool.")]


def malformed(run):
    for s in _tools(run):
        out = s["attrs"].get("tool.output", "")
        if s["attrs"].get("tool.ok") is False or s["status"] == "ERROR":
            return f"{s['name']} failed ({s['attrs'].get('tool.error', 'error')}) but the run still ended"
        try:
            json.loads(out)
        except ValueError:
            return f"{s['name']} output is not valid JSON: {out[:30]!r}"


def loop(run, repeat=3):
    seen = {}
    for s in _tools(run):
        k = (s["attrs"].get("tool.name"), s["attrs"].get("tool.args"))
        seen[k] = seen.get(k, 0) + 1
    for k, c in seen.items():
        if c >= repeat:
            return f"same call {k[0]}{k[1]} made {c} times"


def halluc(run):
    for s in _tools(run):
        n = s["attrs"].get("tool.name")
        if n not in TOOLS:
            return f"called tool {n!r}, which is not registered"


def ungrounded(run):
    """The final answer shares no 4+ letter words with anything a tool returned."""
    outs = " ".join(s["attrs"].get("tool.output", "") for s in _tools(run) if s["attrs"].get("tool.ok", True)).lower()
    ans = run["answer"].lower()
    words = {w.strip(".,") for w in ans.split() if len(w.strip(".,")) >= 4}
    if words and not any(w in outs for w in words):
        return f"answer {run['answer']!r} is not supported by any tool output"


def truncated(run):
    for s in _tools(run):
        if s["attrs"].get("tool.truncated"):
            return "a tool returned a truncated document"


ALL = {"malformed": malformed, "loop": loop, "halluc": halluc, "ungrounded": ungrounded, "truncated": truncated}
