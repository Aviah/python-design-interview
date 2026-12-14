# Python design interview

When AI agents write most of the code, software design skills matter more than ever.

This repo offers a Python software design exercise, for interviews and practice, for developers who work with AI coding agents. The focus is on seeing the bigger picture and keeping software simple, maintainable and extensible.

## Why design matters more with coding agents

Agents are fast at writing code inside a structure. Choosing the structure is still the developer's job, and it decides how well the agents work.

- **Better agent work.** Clear components with small interfaces give an agent a small, well-defined context. A change lands in one well-defined place instead of spreading across the codebase: "add a Markdown formatter" means one new class against one interface. A tangled design forces the agent to read and change code everywhere, which is where mistakes creep in.
- **Safe autonomous work.** Explicit extension points (a new input source, stat, language or format) let an agent add features with little or no change to existing code, and that limits the blast radius. Type hints, typed configs and a strong test suite are guardrails the agent can run on its own: a change that type-checks and passes the tests is much more likely to be right.
- **The human stays in the loop.** When decisions are explicit in the design, the human reviews *decisions*, not walls of code. Small, focused diffs are easy to check. Stage-specific errors show where something failed. The design is the shared map that lets a human steer, review and trust agent output quickly.

In short: good design turns an agent from a fast typist into a reliable collaborator, and keeps the human in control.

## The exercise: stats reporter

A small, lightweight domain that still leaves plenty of room for design decisions: read numbers from different sources, validate them, compute statistics, and format and export a report in several languages and formats.

The small size is only there to fit an interview or a practice session. The skills it targets are the ones real systems need. Treat the reporter as one component of a larger, growing codebase, with more sources, formats and contributors over time, and design it accordingly. If the reporter *were* the whole system, a single file of functions would do (see [the functional version](docs/functional_version.md)).

- [`docs/task.md`](docs/task.md): the task, plus practice exercises that extend it.
- [`docs/design_consider.md`](docs/design_consider.md): design questions to think through, and the principles behind this implementation's answers.
- [`docs/functional_version.md`](docs/functional_version.md): an alternative, function-based design of the same task, and how the two compare.
- `src/python_design_interview/stats_reporter/`: a reference implementation (OO). Short comments in the code mark deliberate trade-offs.
- `src/python_design_interview/stats_functional/`: the functional version, in one file.
- `tests/`: unit tests, and integration tests with reviewed blueprint files.

### How to practice

The task is small enough to finish in a sitting, and rich enough to practice real design: deciding boundaries, interfaces, error handling and extension points, then living with those decisions as you extend the code.

1. Read the task and sketch your own design: components, interfaces, configs, errors, what's fixed and what can be swapped.
2. Go through the design questions and answer them for your design.
3. Compare with the reference implementation and its principles. Where do you disagree, and why?
4. Do the practice exercises, yourself or by directing a coding agent. Check whether each change fits the design or works around it.

### In an interview

The task works best as a conversation, not a coding test. The candidate doesn't have to write all the code; the interesting part is how they think:

- **Understanding the problem:** what do they ask before designing? What's ambiguous in the task, and how do they resolve it?
- **Priorities:** what do they build first, what do they defer, and what do they deliberately leave out?
- **Considerations and trade-offs:** how do they weigh flexibility against simplicity, mutability against safety, inheritance against composition? Can they explain the cost of each choice?
- **Change:** pick a practice exercise and ask how their design would absorb it. What would they need to touch?
- **Working with agents:** which parts would they hand to a coding agent, and how would they review the result?

The design questions give the interviewer prompts, and there is no single right answer: a well-argued trade-off is the goal.

## Quickstart

Requires [uv](https://docs.astral.sh/uv/) (the project targets Python 3.15).

```bash
uv sync                                   # create the environment
uv run pytest                             # all tests, with coverage
uv run pytest -m integration --no-cov     # integration tests only
uv check                                  # type check (ty)
uv run ruff check                         # lint
```

Integration blueprints:
- `uv run pytest -m integration --keep-files` copies the generated reports to `tmp/integration/` for review.
- `--update-blueprints` rewrites `tests/integration/blueprints/` from the current output. Review the git diff before committing.

### Run the demos

```bash
uv run python src/python_design_interview/stats_reporter/runners.py     # OO version
uv run python src/python_design_interview/stats_functional/report.py    # functional version
```

`runners.py` wires a few example reports together: it prints some to stdout, writes others to the system temp directory (and prints their paths), and one fetches numbers from random.org (it's skipped with a message when there is no network access). The functional demo prints one random report to stdout.
