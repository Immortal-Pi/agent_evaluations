# Section 4: Instrumenting a real multi-step agent

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`.
`mini_run.py`, `redact_demo.py`, `cost_per_span.py`, `naming_check.py` run offline on labkit's simulated agent (see section 1 README:
no LLM, no network, seeded numbers, same span and attribute names as the real agent).

**Not run for this kit:** `reference_needs_openai_key/research_agent.py` and `traced_agent.py` are the real agent code from the lectures.
They call the OpenAI API (set `OPENAI_API_KEY`, pip `openai>=1.40 python-dotenv`) and export to a backend on `localhost:6006`.
Run them yourself once your Phoenix is up (section 3).

| Lecture | File |
|---|---|
| 4.1 Building the agent / 4.8 Running it and reading the result | `reference_needs_openai_key/research_agent.py`, `mini_run.py` |
| 4.2 One span per tool call | `mini_run.py` (the `tool.*` lines) |
| 4.3 Prompts and completions on the LLM span | `reference_needs_openai_key/research_agent.py` (`gen_ai.*` attributes) |
| 4.4 Nested spans and sub-agents | `mini_run.py --truncated` |
| 4.5 Token counts and cost per span | `cost_per_span.py` |
| 4.6 Naming and tagging conventions | `naming_check.py` |
| 4.7 Redacting sensitive data | `redact_demo.py` |

## Run

```
$ python mini_run.py
run 1789000000_ok answer='Document about summarise for account ACCT-95463.'
research_run              4020.7 ms  UNSET user=u-019
  llm.step.0                1243.2 ms  UNSET total_tokens=231 usd=5.445e-05
  tool.search                  0.2 ms  UNSET ok=True
  llm.step.1                 736.3 ms  UNSET total_tokens=299 usd=7.005e-05
  tool.fetch                   0.1 ms  UNSET ok=True truncated=False
  subagent.summarise         960.3 ms  UNSET 
    llm.summarise              960.3 ms  UNSET total_tokens=242 usd=4.62e-05
  llm.step.2                1080.6 ms  UNSET total_tokens=282 usd=5.985e-05
```
```
$ python mini_run.py --truncated
run 1789000000_ok answer='Document about compare for account ACCT-71030.'
research_run              4749.6 ms  UNSET user=u-011
  llm.step.0                 779.2 ms  UNSET total_tokens=218 usd=4.395e-05
  tool.search                  0.2 ms  UNSET ok=True
  llm.step.1                 966.5 ms  UNSET total_tokens=330 usd=6.3e-05
  tool.fetch                   0.1 ms  UNSET ok=True truncated=True
  subagent.summarise         874.5 ms  UNSET 
    llm.summarise              874.5 ms  UNSET total_tokens=257 usd=6.15e-05
  subagent.summarise         895.6 ms  UNSET 
    llm.summarise              895.6 ms  UNSET total_tokens=276 usd=5.985e-05
  llm.step.2                1233.3 ms  UNSET total_tokens=304 usd=5.685e-05
```
```
$ python cost_per_span.py
llm.step.0         in= 187 out= 44 usd=0.00005445
llm.step.1         in= 243 out= 56 usd=0.00007005
llm.summarise      in= 220 out= 22 usd=0.00004620
llm.step.2         in= 243 out= 39 usd=0.00005985
sum of LLM spans = 0.00023055   root run.cost_usd = 0.00023055   match=True
```
```
$ python naming_check.py
names breaking the convention: none
```
```
$ python redact_demo.py
captured as-is : Find the summarise note for ACCT-79473 (contact jo0@example.com)
after redact() : Find the summarise note for <acct> (contact <email>)
card number    : pay with <card>please
```

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_attr_check.py
missing: none missing
after deleting tool.ok from one span: [('1789000003_ok', 'tool.search', ['tool.ok'])]
```
