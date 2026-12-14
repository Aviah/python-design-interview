import sys
from pathlib import Path
from typing import NotRequired

import base


class FileExporterConfig(base.BaseExportConfig):
    file: str


class FileExporter(base.BaseExportHandler[FileExporterConfig]):

    ENCODING = 'utf-8'
    _path: Path

    def __init__(self, config: FileExporterConfig):

        super().__init__(config)
        self._path = Path(self._config['file'])

    def _export(self, report: str) -> None:

        # newline='': the formatter owns the line endings (CSV brings its own)
        with open(self._path, 'w', encoding=self.ENCODING, newline='') as f:
            f.write(report)

class StdoutExporterConfig(base.BaseExportConfig):
    encoding: NotRequired[str]


class StdoutExporter(base.BaseExportHandler[StdoutExporterConfig]):

    DEFAULT_ENCODING = 'utf-8'
    _encoding: str

    def __init__(self, config: StdoutExporterConfig):

        super().__init__(config)
        self._encoding = self._config.get('encoding', self.DEFAULT_ENCODING)


    def _export(self, report: str) -> None:

        # Flush pending text output first so the raw bytes keep their order relative to print().
        sys.stdout.flush()
        sys.stdout.buffer.write(report.encode(self._encoding))
        sys.stdout.buffer.flush()
