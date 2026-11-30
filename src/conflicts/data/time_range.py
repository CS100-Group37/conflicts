from typing import assert_never

from dateutil.relativedelta import relativedelta
from datetime import datetime , date
from dataclasses import dataclass
import json

from conflicts.data.dt_off import Repeat
from .as_json import Json
import re

TR_RGX = re.compile(
    r"(?P<H1>\d+)(?::(?P<M1>\d+))?(?P<AmPm1>[PA]M?)?\s*(?:-\s*(?P<H2>\d+)(?::(?P<M2>\d+))?(?P<AmPm2>[AP]m?)?)?(?:[^\S\n]+(?P<Y>\d+)-(?P<M>\d+)-(?P<D>\d+))?$",
    flags=re.I|re.M
)
"""open it in regex101 to understand.
9[:30][(p|a)m?] [-10[:34][(p|a)m?] [2026/09/23]
"""

@Json
@dataclass
class TimeRange:
    """
    A range in time, represented as the range between two time vals, each of an hour and a minute, stored internally in 24 hour format.
    """
    start: datetime
    end: datetime

    def _post_json(self): 
        if isinstance(self.start, str):
            self.start = datetime.fromisoformat(self.start)
        if isinstance(self.end, str):
            self.end = datetime.fromisoformat(self.end)

    @classmethod
    def from_str(cls, s):
        """
        2:30p-5:30p 2026-09-25
        """

        now = datetime.now()

        m = re.match(TR_RGX, s)

        if m==None:
             raise Exception(f"Invalid time range: {s}")

        d = m.groupdict()
        
        gd = lambda k, default: d[k] if (k in d) and d[k]!=None else default
        gdi = lambda k, default: int(d[k]) if (k in d) and d[k]!=None else default
    
        dt = {
            "year": gdi("Y", now.year),
            "month": gdi("M", now.month),
            "day": gdi("D", now.day),
        }

        pm1 = (d["AmPm1"] or d["AmPm2"] or "a")[0].lower() == "p"
        pm2 = (d["AmPm2"] or d["AmPm1"] or "a")[0].lower() == "p"
    
        def to24 ( h, pm ) :
            if h>12:
                 return h
            return h % 12 + (12 if pm else 0)

        has_end = d["H2"] is not None

        start = datetime(
            **dt,
            hour=to24(int(d["H1"]), pm1),
            minute=gdi("M1", 0),
        )

        end = datetime(
            **dt,
            hour=to24(gdi("H2", int(d["H1"])), pm2),
            minute=gdi("M2", 0) if has_end else gdi("M1", 0),
        )

        return cls(start, end)

    def to_str(self):
        return f"{self.start.hour}:{self.start.minute:02}-{self.end.hour}:{self.end.minute:02} {self.start.year}-{self.start.month}-{self.start.day}"

    def add_fixed_offset(self, rep: Repeat):
        if rep == None:
            return 

        d = None

        match rep.typ:
            case Repeat.Type.DAILY:
                d = relativedelta(days=rep.num)
            case Repeat.Type.WEEKLY:
                d = relativedelta(weeks=rep.num)
            case Repeat.Type.MONTHLY:
                d = relativedelta(months=rep.num)
            case Repeat.Type.YEARLY:
                d = relativedelta(years=rep.num)
            case _:
                assert_never(rep.typ)

        self.start += d
        self.end += d
