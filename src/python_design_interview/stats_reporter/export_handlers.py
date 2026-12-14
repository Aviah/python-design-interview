import sys
from pathlib import Path
from typing import NotRequired

import base

class FileExporterConfig(base.BaseExportConfig):
    file: str


class FileExporter(base.BaseExportHandler):

    _path: Path

    def __init__(self,  config:FileExporterConfig):

        self._path = Path(config['file'])
        super().__init__(config)

    def _export(self, report: str):

        with open(self._path, 'w') as f:
            f.write(report)

class StdoutExporterConfig(base.BaseExportConfig):
    encoding: NotRequired[str]


class StdoutExporter(base.BaseExportHandler):

    DEFAULT_ENCODDING = 'utf-8'
    _encoding: str

    def __init__(self, config: StdoutExporterConfig):

        self._encoding = config.get('encoding', self.DEFAULT_ENCODDING)
        super().__init__(config)


    def _export(self, report: str):

        # Flush pending text output first so the raw bytes keep their order relative to print().
        sys.stdout.flush()
        sys.stdout.buffer.write(report.encode(self._encoding))
        sys.stdout.buffer.flush()








