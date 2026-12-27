# Evals

Every number in the main README must come from a script in this directory, with
its output saved in `results/`. No evals exist yet.

| Planned eval | Measures |
|---|---|
| Runner latency | p50 and p95 time per test run |
| Hidden-test mutation score | How many injected mutants the hidden tests catch |
| Fix-leak rate | How often the assistant reveals a fix, with and without the guardrail |
| Trap validity rate | How many generated traps pass visible tests and fail a hidden one |
| Judge agreement | How often the LLM scorecard matches hand-graded transcripts |
