"""4.1 - 4.4, 4.8: one agent run as spans: a root, an llm span per step, a tool span per tool call, a nested sub-agent.
    python mini_run.py            a healthy run
    python mini_run.py --truncated   a tool returns a cut-off document; watch the sub-agent run twice"""
import sys
from labkit import make_runs
from show_trace import show

inject = {"truncated": 1.0} if "--truncated" in sys.argv else {}
show(make_runs(1, seed=5, inject=inject)[0])
