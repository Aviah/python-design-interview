# Stats reporter: a functional version

The same task as the OO version in `src/python_design_interview/stats_reporter/` (see [task.md](task.md)), producing the same reports, written with plain functions instead of classes. The code is in `src/python_design_interview/stats_functional/report.py`. It exists for comparison: two working designs side by side make the trade-offs concrete.

## The approach: naive, but not dumb

- **Plain functions and plain data.** Numbers are lists, configs are plain dicts, results are a `dict[str, float]`.
- **Dispatch by name.** Small dicts map a name to a function (`"json"` → `read_json`, `"csv"` → `format_csv`). There are no class hierarchies or base classes.
- **Short, single-purpose functions** that a reviewer can follow top to bottom in one file.
- **Built-in exceptions.** `FileNotFoundError`, `json.JSONDecodeError`, `TypeError` and `ValueError` (with a clear message) propagate as they are. There are no domain errors.
- **Independent.** It has its own language strings and shares no code with the OO version.

## Structure

One file, `report.py`, read top to bottom:

```
read_source(source)        -> numbers   # dispatch: read_json | read_web | read_random
validate(numbers, stats)                 # non-empty, not too many, finite numbers, enough for each stat
compute(numbers, stats)    -> results   # STATS: name -> function
format_report(fmt, results, language, numbers) -> text   # dispatch: format_text | format_json | format_csv
export(target, text)                     # dispatch: write_file | write_stdout
run_report(source, stats, language, fmt, target)          # the whole pipeline, in four lines
```

Sources and targets are dicts with a `"type"` key, e.g. `{"type": "json", "file": "nums.json", "key": "numbers"}` or `{"type": "file", "path": "out.csv"}`.

## Trade-offs compared with the OO version

Context matters. For a task of exactly this size, this version is a perfectly good answer. But the exercise is a small stand-in for designing a component of a larger system that has to grow, and that's the setting to judge both versions in.

**It gains:**
- less code and less ceremony: no base classes, generics or config types
- it reads top to bottom, so the whole flow fits on one screen
- adding something is easy to find: write a function, add it to the right dict

**It gives up:**
- **Where an extension lands:** adding a format or source means editing this module, not just adding code next to it. It's fine at this size, but it doesn't scale to many contributors or plugins.
- **Error attribution:** a `ValueError` doesn't say which stage failed, so callers need to know which errors each step can raise.
- **Typing:** configs are untyped dicts and names are plain strings, so a typo in `"type"` or a missing key fails only at runtime.
- **State and reuse:** nothing is "configured once". Every call passes all of its inputs.

## How it's checked

`tests/integration/test_functional_blueprints.py` runs the same 3 scenarios as the OO blueprint tests, with the same input data, the same fake network and the same blueprint files, and it must match them exactly.
