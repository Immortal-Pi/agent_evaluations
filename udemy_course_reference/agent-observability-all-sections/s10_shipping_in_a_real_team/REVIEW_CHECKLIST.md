# Observability in code review (lecture 10.3)

Copy into your pull request template. A change that touches an agent is not done until:

- [ ] Every new tool call has its own span named `tool.<name>` with `tool.name`, `tool.args`, `tool.ok` (see s04 `naming_check.py`).
- [ ] Every new LLM call records model, input/output tokens and cost on the span.
- [ ] Anything a user can type is passed through redaction BEFORE it becomes an attribute.
- [ ] A new failure mode has a detector (see s06) or a written reason why not.
- [ ] Spans use `BatchSpanProcessor`, and the process calls `force_flush()` before a hard exit (see s02 `flush_demo.py`).
- [ ] Attribute cardinality is bounded: no raw user text or ids in span NAMES.
- [ ] The change says which dashboard or alert it moves, and who owns that alert (lecture 10.2).
