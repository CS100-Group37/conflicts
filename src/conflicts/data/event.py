from dataclasses import dataclass
import json
from typing import override

from .as_json import Json
from .dt_off import Repeat
from .time_range import TimeRange

type Opt[T] = T|None
"""Option type. T|None"""

@Json
@dataclass
class Event:
    """an event. can optionally have a repeat."""

    title: str
    time: TimeRange
    rep: Opt[Repeat]

    def to_str(self):
        s = f"'{self.title}' {self.time.to_str()}"
        if self.rep is not None:
            s += f" (repeats {self.rep.to_str()})" 

        return s
        

    def _post_json(self):
        self.time = TimeRange.from_dict(self.time)
        if (self.rep==None):
            return
        self.rep = Repeat.from_dict(self.rep)
