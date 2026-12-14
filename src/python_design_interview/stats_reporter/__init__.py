"""
Stats reporter: a small design demo.

Modules use flat imports (`import base`) for brevity; see the extra-paths/pythonpath settings in pyproject.toml.
Never mix in package-path imports (`python_design_interview.stats_reporter.base`): the module would load
twice, creating duplicate classes.
"""
