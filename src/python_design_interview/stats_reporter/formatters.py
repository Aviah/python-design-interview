import csv
import io
import json
from collections.abc import Iterator

from base import BaseFormatter, ReportContent
from type_defs import Numbers, Results, StatName


class TextFormatter(BaseFormatter):

    DECIMAL_PLACES = 2
    FIRST_ITEMS = 10  # The content's first_items_label names this number
    LINE_FORMAT = f"{{label}}: {{value:.{DECIMAL_PLACES}f}}\n"

    def _rows(self, results: Results) -> Iterator[str]:
        k: StatName
        for k in sorted(results):
            yield self.LINE_FORMAT.format(label=k, value=results[k])

    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:

        first_items = [round(x, self.DECIMAL_PLACES) for x in nums[: self.FIRST_ITEMS]]
        output = f"{content.title}\n{content.intro}\n{content.first_items_label}: {first_items}\n"
        for row in self._rows(results):
            output += row

        return output


class JsonFormatter(BaseFormatter):

    DECIMAL_PLACES = 2

    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:

        output = {
            'title': content.title,
            'intro': content.intro,
            'stats': {}
        }

        for k, v in results.items():
            output['stats'][k] = round(v, self.DECIMAL_PLACES)

        return json.dumps(output)


class CsvFormatter(BaseFormatter):

    LABEL_COLUMN = "Stat"
    VALUE_COLUMN = "Value"
    DECIMAL_PLACES = 2

    def _rows(self, results: Results) -> Iterator[list[str | float]]:

        yield [self.LABEL_COLUMN, self.VALUE_COLUMN]
        k: StatName
        for k in sorted(results):
            yield [k, round(results[k], self.DECIMAL_PLACES)]

    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:

        buf = io.StringIO()
        writer = csv.writer(buf)
        for row in self._rows(results):
            writer.writerow(row)

        return buf.getvalue()
