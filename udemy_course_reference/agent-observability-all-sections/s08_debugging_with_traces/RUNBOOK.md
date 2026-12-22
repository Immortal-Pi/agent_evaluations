# Agent Incident Runbook

Distilled from 37 logged investigations in `agent/run_log.txt` (~32k
words, and still growing). If you are holding a pager, start at step 1
and do not skip.

## 0. Before you touch anything
- `run.duration_s` on the ROOT is the run's duration. `max(end)-min(start)`
  is wrong by 2400x when a post-hoc span is attached (8.1).
- Never sum a flat span list: nested spans double-count. 10.74s of children
  for an 8.261s run (8.1).

## 1. Find the run  (8.2)
- Convert the complaint into filters over `run.query`, time, and the answer.
  Be generous with the window: you are narrowing, not identifying.
- Use `run.user` FIRST if you have it: 195 -> 4 with it, 195 -> 38 without.
- `python agent/find_run.py [--user U]`

## 2. Is the complaint even correct?  (8.2)
- 50 of 67 "the number is too low" answers were CORRECT: a per-day or
  per-unit figure compared against a monthly total.
- Check this BEFORE debugging anything.

## 3. Read the trace  (8.1)  `python agent/read_trace.py <prefix>`
In this order, errors LAST:
1. what was asked / what was returned (`run.query`, `run.answer`)
2. how long, and where it went BY SPAN TYPE
3. the shape (`run.steps`, `run.tool_calls`)
4. NOW the errors - and for each, what happened AFTER it

An ERROR span is a moment, not a verdict. On the specimen trace the only
red span was a `tool.calc` the agent recovered from; the run was correct.

## 4. Compare against a good run  (8.3)  `python agent/diff_traces.py G B`
- MATCH ON THE QUESTION. Re-run it if you have to; it costs a fraction of
  a cent. Unmatched pairs manufacture 7 plausible findings, none real.
- Diff PAYLOADS before structure. On a real stale-document bug the
  structural diff gave 3 noise findings; the payload diff was ONE line.
- Two GOOD runs of the same question differ by ~0.1s and ~3 tokens. Treat
  any structural difference smaller than that as noise.

## 5. Zoom out to the session  (8.4)  `python agent/sessions.py`
- No session id exists by default; reconstruct at a 300s gap (stable from
  5 min to 1 h).
- Repeated questions are the cheapest dissatisfaction signal you have, and
  they are invisible inside any single trace.
- Compare CONCLUSIONS, not answer text: raw text said 20 of 27 repeats
  "differed"; comparing numbers not already in the question said 2.

## 6. Hand it over  (8.5)  `python agent/export_trace.py <prefix>`
- Send a summary, not a dump: 15,826 bytes -> 2,834.
- Redact ON THE WAY OUT regardless of capture config: redaction was
  enabled on 2 of 198 runs and 77 runs carry an email or account number.
- Print what you removed. Keep internal doc ids: they are the vocabulary
  of the bug.

## Standing checks (not incident-time)
- `agent/silent_failure_alert.py` - contract / shape / empty-result / retried
- `agent/drift_check.py` - grounded rate, bucketed by RUN time
- `agent/review_queue.py` - disputed verdicts, ranked by ISOLATION
- `agent/injection_check.py` - instruction text and unjustified fetches

## The habit that found every bug in this project
When a measurement tells you what you wanted to hear, find out why before
you believe it. 54 recorded wrong turns; the ones that mattered were all
caught by asking that question one more time.
