# Section 3: Standing up a real backend

**Needs:** Python 3.10+, `pip install opentelemetry-api==1.44.0 opentelemetry-sdk==1.44.0`. Docker only for the files in `reference_needs_docker/`.

**Not run for this kit:** `reference_needs_docker/` (Phoenix one-liner and the Langfuse compose file). They are the exact files the
lectures use; copy `.env.example` to `.env`, fill in your own secrets, then `docker compose -f docker-compose.langfuse.yaml up -d`.
Never reuse the placeholder secrets. Phoenix has **no authentication by default**: do not expose port 6006 (lecture 3.7).

| Lecture | File |
|---|---|
| 3.1 Backend landscape / 3.6 Self-hosted vs managed | (discussion, no code) |
| 3.2 Phoenix with Docker | `reference_needs_docker/phoenix_up.sh` |
| 3.3 Reading an incident in Phoenix / 3.5 Two backends, one trace | use a trace from `s01`'s `labkit.py` and your backend UI |
| 3.4 Langfuse full stack | `reference_needs_docker/docker-compose.langfuse.yaml` |
| 3.7 Securing the backend | the note above, compose file `.env.example` |
| 3.8 Retention, storage, sampling budget | `storage_budget.py` (measured on simulated spans) |

## Run

```
$ python storage_budget.py
measured: 8.0 spans/run, 437 bytes/span (JSON)
100,000 runs/day x sample 1 x 30 days = 10.5 GB stored
at $0.023/GB-month: $0.24/month
```
```
$ python storage_budget.py --sample 0.1 --retention-days 14
measured: 8.0 spans/run, 437 bytes/span (JSON)
100,000 runs/day x sample 0.1 x 14 days = 0.5 GB stored
at $0.023/GB-month: $0.01/month
```

Bytes per span and spans per run here come from labkit's simulated spans, not from your backend: measure your own with
your real traces before you size anything.

## Exercise
`EXERCISE.md`, solution:

```
$ python solution_fit_budget.py
largest fraction under $5/month: 0.41  (cost 4.94; at 0.42: 5.06)
```
