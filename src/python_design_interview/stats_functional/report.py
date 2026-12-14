"""
Stats reporter, functional version: plain functions, plain data, dispatch by name.

Pipeline: read_source -> validate -> compute -> format_report -> export (wired in run_report).
Sources and targets are dicts with a "type" key, e.g. {"type": "json", "file": "nums.json"}.
"""

import csv
import io
import json
import math
import random
import statistics
import sys
import urllib.request
from collections.abc import Callable
from typing import Any

type Numbers = list[float]
type Results = dict[str, float]
type Config = dict[str, Any]

MAX_NUMBERS = 1_000_000
DECIMAL_PLACES = 2

FIRST_ITEMS = 10
URL_TIMEOUT_SECONDS = 10

CONTENT: dict[str, tuple[str, str, str]] = {  # language -> (title, intro, first-items label)
    "en": (
        "Statistics Report",
        "This report summarizes the key statistics calculated from the input data.",
        "First 10 items",
    ),
    "it": (
        "Rapporto statistico",
        "Questo rapporto riassume le principali statistiche calcolate dai dati di input.",
        "Primi 10 elementi",
    ),
    "es": (
        "Informe estadístico",
        "Este informe resume las principales estadísticas calculadas a partir de los datos de entrada.",
        "Primeros 10 elementos",
    ),
}


# --- Input ---


def read_json(source: Config) -> Numbers:
    with open(source["file"], encoding="utf-8") as f:
        data = json.load(f)
    numbers = data[source["key"]] if source.get("key") else data
    if not isinstance(numbers, list):
        raise TypeError("JSON content is not a list")
    return numbers


def read_web(source: Config) -> Numbers:
    url = (
        "https://www.random.org/integers/"
        f"?num={source.get('len', 10)}&min={source['min']}&max={source['max']}"
        "&col=1&base=10&format=plain&rnd=new"
    )
    with urllib.request.urlopen(url, timeout=URL_TIMEOUT_SECONDS) as response:
        text = response.read().decode("utf-8")
    return [float(line) for line in text.split()]


def read_random(source: Config) -> Numbers:
    low, high = source.get("range", (0.0, 1.0))
    return [random.uniform(low, high) for _ in range(source.get("len", 100))]


READERS: dict[str, Callable[[Config], Numbers]] = {
    "json": read_json,
    "web": read_web,
    "random": read_random,
}


def read_source(source: Config) -> Numbers:
    return READERS[source["type"]](source)


# --- Validation and statistics ---

STATS: dict[str, Callable[[Numbers], float]] = {
    "SUM": sum,
    "AVG": statistics.mean,
    "MEDIAN": statistics.median,
    "MIN": min,
    "MAX": max,
    "COUNT": len,
    "STDEV": statistics.stdev,
}
MIN_NUMBERS = {"STDEV": 2}  # stats that need more than one number


def is_finite_number(x: object) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def validate(numbers: Numbers, stats: list[str]) -> None:
    if not numbers:
        raise ValueError("No numbers")
    if len(numbers) > MAX_NUMBERS:
        raise ValueError(f"Too many numbers: {len(numbers)} > {MAX_NUMBERS}")
    if not all(is_finite_number(x) for x in numbers):
        raise ValueError("All items must be finite numbers")
    required = max((MIN_NUMBERS.get(name, 1) for name in stats), default=1)
    if len(numbers) < required:
        raise ValueError(f"At least {required} numbers are required")


def compute(numbers: Numbers, stats: list[str]) -> Results:
    return {name: STATS[name](numbers) for name in stats}


# --- Formatting ---


def format_text(results: Results, language: str, numbers: Numbers) -> str:
    title, intro, items_label = CONTENT[language]
    first_items = [round(x, DECIMAL_PLACES) for x in numbers[:FIRST_ITEMS]]
    lines = [f"{name}: {results[name]:.{DECIMAL_PLACES}f}\n" for name in sorted(results)]
    return f"{title}\n{intro}\n{items_label}: {first_items}\n" + "".join(lines)


def format_json(results: Results, language: str, numbers: Numbers) -> str:
    title, intro, _ = CONTENT[language]
    stats = {name: round(value, DECIMAL_PLACES) for name, value in results.items()}
    return json.dumps({"title": title, "intro": intro, "stats": stats})


def format_csv(results: Results, language: str, numbers: Numbers) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Stat", "Value"])
    for name in sorted(results):
        writer.writerow([name, round(results[name], DECIMAL_PLACES)])
    return buffer.getvalue()


FORMATTERS: dict[str, Callable[[Results, str, Numbers], str]] = {
    "text": format_text,
    "json": format_json,
    "csv": format_csv,
}


def format_report(fmt: str, results: Results, language: str, numbers: Numbers) -> str:
    return FORMATTERS[fmt](results, language, numbers)


# --- Export ---


def write_file(target: Config, text: str) -> None:
    with open(target["path"], "w", encoding="utf-8", newline="") as f:  # the formatter owns the line endings
        f.write(text)


def write_stdout(target: Config, text: str) -> None:
    sys.stdout.flush()  # keep order with any pending print() output
    sys.stdout.buffer.write(text.encode(target.get("encoding", "utf-8")))
    sys.stdout.buffer.flush()


EXPORTERS: dict[str, Callable[[Config, str], None]] = {
    "file": write_file,
    "stdout": write_stdout,
}


def export(target: Config, text: str) -> None:
    EXPORTERS[target["type"]](target, text)


# --- Pipeline ---


def run_report(source: Config, stats: list[str], language: str, fmt: str, target: Config) -> None:
    numbers = read_source(source)
    validate(numbers, stats)
    results = compute(numbers, stats)
    export(target, format_report(fmt, results, language, numbers))


if __name__ == "__main__":
    run_report(
        source={"type": "random", "len": 20, "range": (1.0, 100.0)},
        stats=list(STATS),
        language="en",
        fmt="text",
        target={"type": "stdout"},
    )
