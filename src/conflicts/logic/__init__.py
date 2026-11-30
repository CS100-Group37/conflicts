"""
functions for computing whether or whether not two events are at the same time
"""

from datetime import datetime
import typing

from conflicts.data.time_range import TimeRange
from conflicts.data.dt_off import Repeat
from conflicts.data.event import Event

def _minutes(dt)->int:
    return dt.hour * 60 + dt.minute

def coincides(time: TimeRange, e: Event) -> bool:
    # begining hour of event one
    e_begin, e_end = _minutes(e.time.start), _minutes(e.time.end)
    t_begin, t_end = _minutes(time.start), _minutes(time.end)

    if not (t_begin <= e_end and e_begin <= t_end):
        return False

    e_date = e.time.start.date()
    t_date = time.start.date()
    days = (t_date - e_date).days

    if days < 0:
        return False

    if e.rep is None:
        return days == 0

    if days == 0:
        return True

    match e.rep.typ:
        case Repeat.Type.DAILY:
            return days % e.rep.num == 0

        case Repeat.Type.WEEKLY:
            return days % (7 * e.rep.num) == 0

        case Repeat.Type.MONTHLY:
            months = (t_date.year - e_date.year) * 12 + (t_date.month - e_date.month)
            return t_date.day == e_date.day and months % e.rep.num == 0

        case Repeat.Type.YEARLY:
            return (
                t_date.month == e_date.month
                and t_date.day == e_date.day
                and (t_date.year - e_date.year) % e.rep.num == 0
            )

        case _: typing.assert_never(e.rep.typ)
