from dataclasses import dataclass
from enum import StrEnum
import os
import json
import sys
from conflicts.args import Args
from conflicts.logic import coincides
from conflicts.db import Conn
from conflicts.data.dt_off import Repeat
from conflicts.data.event import Event, Opt
from conflicts.data.time_range import TimeRange

type State = list[Event]


### arg is a list of strings
### Example: add "class"  2-3p -> { title: class, time: "2-3p" }
### Example: add "shower"  2-3:30a +d -> { title: class, time: "2-3p", repeat: "+d" }
def parse_add_arg(arg):
    ret = {"title": arg[0]}
    time_parts = [arg[1]]

    for item in arg[2:]:
        if item.startswith("+"):
            ret["repeat"] = item
        else:
            time_parts.append(item)  # a date

    ret["time"] = " ".join(time_parts)
    return ret

#TODO: 2
# arg is a list of strings
# transform query 1:30p -> { time: "1:30p" }
# transform query 9a +2w -> { time: "9a", date_offset: "+2w" }
# transform query 9a 2026-09-23 -> { time: "9a", date: "2026-09-23" }
# (whether or not it starts with a "+" determines if it is date_offset or date)
def parse_query_arg (arg) :
    ret = {}
    for item in arg:
        if item.startswith("+"):
            ret["date_offset"] = item
        elif "-" in item and len(item) == 10:
            ret["date"] = item
        else:
            ret["time"] = item
    return ret

def use_arg(state: State, arg):
    print(arg)
    if arg[1] == "add":
        o = parse_add_arg(arg[2:])
        state.append(Event(
            title = o["title"],
            time = TimeRange.from_str(o["time"]),
            rep = Repeat.from_str(o["repeat"]) if "repeat" in o else None
        ))


def main():
    ar = Args.parse(sys.argv)

    c = Conn(os.getenv("CONFLICTS_DB", "./conflicts.json"))

    st = c.read()

    if ar.typ == Args.Type.LIST:
        for it in st:
            print(f"[*] {it.to_str()}")
        exit(0)
    if ar.typ == Args.Type.ADD:
        st += [Event(
            title = ar.add_title,
            time = ar.add_range,
            rep = ar.add_rep,
        )]
        print(f"[+] {st[-1].to_str()}")
        c.write(st)
        exit(0)

    if ar.typ == Args.Type.QUERY:
        assert(ar.query_range!=None)
        ar.query_range.add_fixed_offset(ar.query_dtoff)

        for ev in st:
            if coincides(ar.query_range, ev):
                print(f"[!] {ev.to_str()}")
        
if __name__ == "__main__": main()
