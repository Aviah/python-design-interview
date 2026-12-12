import csv
import io
import json
import urllib.request

from base import BaseFormatter
from python_design_interview.stats_reporter.base import ReportContent
from type_defs import *

class TextFormatter(BaseFormatter):

    DECIMAL_PLACES = 2
    LINE_FORMAT = "{{label}}: {{value:.{decimal_places}f}}\n".format(decimal_places=DECIMAL_PLACES)

    def _rows(self, results: Results):
        k: StatName
        for k in sorted(results):
            yield self.LINE_FORMAT.format(label=k, value=results[k])

    def _formatted(self, results: Results, content: ReportContent, nums: Numbers) -> str:

        output = content.title + content.intro
        output += f"First 10 items: {[round(x, self.DECIMAL_PLACES) for x in nums[:10]]}\n"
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

        for k,v in results.items():
            output['stats'][k] = round(v, self.DECIMAL_PLACES)

        return json.dumps(output)


class CsvFormatter(BaseFormatter):

    LABEL_COLUMN = "Stat"
    VALUE_COLUMN = "Value"
    DECIMAL_PLACES = 2

    def _rows(self, results: Results):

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
