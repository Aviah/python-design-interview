# Reporter task

Write a statistics reporter module.

1. **Input:** the reporter reads data from multiple sources, such as CSV files, JSON files, the web or a random number generator.
2. **Numbers:** whatever the source, the input ends up as a sequence of numbers.
3. **Statistics:** the reporter computes statistics on the numbers, e.g. SUM and AVERAGE.
4. **Output:** the report is exported to a file.
5. **Languages and formats:** the report supports more than one language and more than one output format.
6. **Extensibility:** a developer can easily add data sources, statistics, languages and formats.

Design first: before writing code, sketch the components, their interfaces and how they connect. [design_consider.md](design_consider.md) lists the questions worth answering.


# Practice: extend it

Each exercise tests one extension point. A good design lets you add the feature mostly by adding code, not by changing existing code. For each one, notice what you had to touch, and why.

You can do them yourself, or direct a coding agent and review whether its change respects the design.

1. **CSV input:** add a CSV input handler (from the original spec, not yet implemented). Which column, a header or not?
2. **A new statistic:** add `RANGE` (max − min) or `MODE`. What else had to change besides the new calc (e.g. the label type)?
3. **A new language:** add French content.
4. **A new format:** add a Markdown formatter (a table of stats).
5. **Several targets:** export one formatted report to both a file and stdout. Where does that responsibility belong?
6. **Immutable report:** remove the setters and support changes through `with_*` methods that return a new report. What happens to the type parameters?
7. **Presentation options:** make the decimal places configurable per report. Formatter config, or report config?
8. **Failure behavior:** a web source is flaky. Add retries without touching the other handlers. Where does retry logic fit in the get/extract split?
9. **Config validation:** reject a bad config (a web `min` above `max`, a negative `len`) when the handler is created. Which error should it raise?
