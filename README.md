# AI debugging interview simulator

Practise debugging an unfamiliar codebase against the clock, with an AI assistant
that gives hints but not the fix, and is sometimes wrong.

**Status: early development.** Only scenario config validation works today. You
cannot run an interview yet.

## How it will work

1. You get a multi-file repo with seeded bugs, visible tests and a time limit.
2. You reproduce, localise, fix and verify, asking the assistant for hints.
3. On submit, hidden tests check whether you fixed the cause or only the symptom.
4. A scorecard reviews how you worked, including whether you verified the AI's claims.

## Progress

- [x] Scenario config format and validation
- [ ] Docker test runner
- [ ] First scenario: a FastAPI loan system
- [ ] Interview session with timer
- [ ] Constrained assistant and leak guardrail
- [ ] Verified traps and scorecard

## Development

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run pytest
uv run ruff check
uv run debugsim validate tests/fixtures/scenarios/tiny
```

## Layout

| Path | Contents |
|---|---|
| `src/debugsim/` | The engine, which knows nothing about a scenario's language |
| `scenarios/` | Interview content: app, tests and seeded defects |
| `evals/` | Scripts behind every published measurement |
| `tests/` | Engine tests |

Scenario answers and hidden tests are public in this repo. The simulator is meant
for honest self-practice, so avoid browsing `scenarios/` before you attempt one.

## License

MIT
