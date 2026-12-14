import json
import random
import urllib.request
from pathlib import Path
from typing import Any, NotRequired, Optional

import base
from type_defs import Numbers


class JsonInputHandlerConfig(base.BaseInputConfig):
    file: str
    key: NotRequired[str]


class JsonInputHandler(base.BaseInputHandler):

    _path: Path
    _key: Optional[str] = None

    def __init__(self, config: JsonInputHandlerConfig):

        self._path = Path(config['file'])
        self._key = config.get('key')
        super().__init__(config)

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


class RandomInputHandler(base.BaseInputHandler):

    DEFAULT_NUMBERS_LEN  = 100
    _min: Optional[float] = None
    _max: Optional[float] = None

    def __init__(self, config: RandomInputHandlerConfig):

        self._len = config.get('len', self.DEFAULT_NUMBERS_LEN)
        range_ = config.get('range')
        if range_:
            self._min, self._max = range_
        super().__init__(config)

    def _get(self) -> Any:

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


class WebInputHandler(base.BaseInputHandler):

    DEFAULT_NUMBERS_LEN  = 10
    _min: Optional[float]
    _max: Optional[float]
    _url = "https://www.random.org/integers/?num={len_}&min={min_}&max={max_}&col=1&base=10&format=plain&rnd=new"

    def __init__(self, config: WebInputHandlerConfig):

        self._len = config.get('len', self.DEFAULT_NUMBERS_LEN)
        self._min = config['min']
        self._max = config['max']
        super().__init__(config)

    def _get(self) -> Any:

        url = self._url.format(len_=self._len, min_=self._min, max_=self._max)
        with urllib.request.urlopen(url) as resp:
            text = resp.read().decode("utf-8")

        return text


    def _extract(self, resource: Any) -> Numbers:

        nums: Numbers = [float(line) for line in resource.split()]
        return nums






