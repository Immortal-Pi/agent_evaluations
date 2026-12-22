"""4.7: redact on the way OUT, before the attribute is set. The three patterns are the course agent's own."""
import re
from labkit import make_runs

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,16}\b")
ACCT_RE = re.compile(r"\bACCT-\d{4,}\b")


def redact(text):
    text = EMAIL_RE.sub("<email>", text)
    text = CARD_RE.sub("<card>", text)
    return ACCT_RE.sub("<acct>", text)


run = make_runs(1, seed=5)[0]
q = run["query"]
print("captured as-is :", q)
print("after redact() :", redact(q))
print("card number    :", redact("pay with 4111 1111 1111 1111 please"))
