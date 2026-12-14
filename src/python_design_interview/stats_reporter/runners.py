from pathlib import Path

import contents
import formatters
import export_handlers
import input_handlers
import calcs
from report import StatsReport

DATA_DIR = Path(__file__).resolve().parent / "data"


def main() -> None:
    report = StatsReport(
        content=contents.english_content,
        formatter=formatters.TextFormatter(),
        input_handler=input_handlers.RandomInputHandler({}),
        export_handler=export_handlers.StdoutExporter({}),
        stats_calcs=[calcs.MaxCalc(), calcs.MinCalc(), calcs.SumCalc(), calcs.AvgCalc(), calcs.CountCalc()],
    )
    report.report()

    report = StatsReport(
        content=contents.english_content,
        formatter=formatters.TextFormatter(),
        input_handler=input_handlers.JsonInputHandler({'file': str(DATA_DIR / 'nums_array.json')}),
        export_handler=export_handlers.FileExporter({'file': '/tmp/report_from_json_array.txt'}),
        stats_calcs=[calcs.CountCalc(), calcs.SumCalc()],
    )
    report.report()
    report.input_handler = input_handlers.JsonInputHandler({'file': str(DATA_DIR / 'nums_key.json'), 'key': 'numbers'})
    report.export_handler = export_handlers.StdoutExporter({})
    print("-----")
    report.report()

    # Explicit construction
    input_config: input_handlers.RandomInputHandlerConfig = {'len': 15, 'range': (100, 200)}
    export_config: export_handlers.FileExporterConfig = {'file': '/tmp/report_from_json_key.txt'}
    content = contents.italian_content
    formatter = formatters.JsonFormatter()
    input_handler = input_handlers.RandomInputHandler(config=input_config)
    export_handler = export_handlers.FileExporter(config=export_config)
    stats = [
        calcs.SumCalc(),
        calcs.AvgCalc(),
        calcs.StdevCalc(),
        calcs.MedianCalc(),
        calcs.MinCalc(),
        calcs.MaxCalc()
    ]

    report1 = StatsReport(
        content=content,
        formatter=formatter,
        input_handler=input_handler,
        export_handler=export_handler,
        stats_calcs=stats,
    )

    report1.report()

    web_input_config: input_handlers.WebInputHandlerConfig = {'min': 1000, 'max': 2000}
    export_config = {'file': '/tmp/report2.csv'}
    web_input_handler = input_handlers.WebInputHandler(web_input_config)
    export_handler = export_handlers.FileExporter(export_config)
    content = contents.spanish_content
    csv_formatter = formatters.CsvFormatter()
    report2 = StatsReport(
        content=content,
        formatter=csv_formatter,
        input_handler=web_input_handler,
        export_handler=export_handler,
        stats_calcs=stats,
    )
    report2.report()


if __name__ == "__main__":
    main()
