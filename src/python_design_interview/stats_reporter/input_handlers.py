import json
import random
import urllib.request
from pathlib import Path
from typing import Any, NotRequired

import base
from type_defs import Numbers


class JsonInputHandlerConfig(base.BaseInputConfig):
    file: str
    key: NotRequired[str]


class JsonInputHandler(base.BaseInputHandler[JsonInputHandlerConfig]):

    _path: Path
    _key: str | None = None

    def __init__(self, config: JsonInputHandlerConfig):

        super().__init__(config)
        self._path = Path(self._config['file'])
        self._key = self._config.get('key')

    def _get(self) -> Any:
        """Fetch only: the raw file text. Parsing is part of extraction."""
        return self._path.read_text(encoding="utf-8")

    def _extract(self, resource: Any) -> Numbers:
        data = json.loads(resource)
        nums: Numbers
        if self._key:
            nums = data[self._key]
        else:
            nums = data

        if not isinstance(nums, list):
            raise TypeError("JSON file content is not a list")
        return nums


class RandomInputHandlerConfig(base.BaseInputConfig):
    len: NotRequired[int]
    range: NotRequired[tuple[float, float]]


class RandomInputHandler(base.BaseInputHandler[RandomInputHandlerConfig]):

    DEFAULT_NUMBERS_LEN  = 100
    _min: float | None = None
    _max: float | None = None

    def __init__(self, config: RandomInputHandlerConfig):

        super().__init__(config)
        self._len = self._config.get('len', self.DEFAULT_NUMBERS_LEN)
        range_ = self._config.get('range')
        if range_:
            self._min, self._max = range_

    def _get(self) -> Any:
        # The "resource" is a sampler function. It's a slightly forced fit, but it keeps the
        # get/extract contract, so a failure still maps to its pipeline stage.
        if self._min is not None and self._max is not None:
            return lambda x, y: random.uniform(x, y)

        return lambda x,y: random.random()

    def _extract(self, resource: Any) -> Numbers:

        return [resource(self._min, self._max) for _ in range(self._len)]

"""
url = "https://www.random.org/integers/?num=10&min=150&max=975&col=1&base=10&format=plain&rnd=new"

with urllib.request.urlopen(url) as resp:
    text = resp.read().decode("utf-8")

"""
class WebInputHandlerConfig(base.BaseInputConfig):
    len: NotRequired[int]
    min: int
    max: int


class WebInputHandler(base.BaseInputHandler[WebInputHandlerConfig]):

    DEFAULT_NUMBERS_LEN  = 10
    _min: float | None
    _max: float | None
    _url = "https://www.random.org/integers/?num={len_}&min={min_}&max={max_}&col=1&base=10&format=plain&rnd=new"

    def __init__(self, config: WebInputHandlerConfig):

        super().__init__(config)
        self._len = self._config.get('len', self.DEFAULT_NUMBERS_LEN)
        self._min = self._config['min']
        self._max = self._config['max']

    def _get(self) -> Any:

        url = self._url.format(len_=self._len, min_=self._min, max_=self._max)
        with urllib.request.urlopen(url) as resp:
            text = resp.read().decode("utf-8")

        return text


    def _extract(self, resource: Any) -> Numbers:

        nums: Numbers = [float(line) for line in resource.split()]
        return nums






