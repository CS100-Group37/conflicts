from enum import StrEnum
from sys import exit

from conflicts.data.dt_off import Repeat
from conflicts.data.event import Opt
from conflicts.data.time_range import TimeRange


class Args:
    """
    cli args passed in
    """

    args: list[str]

    class Type(StrEnum):
        QUERY = "query"
        ADD = "add"
        LIST = "list"

    typ: Type

    add_title: Opt[str]
    add_range: Opt[TimeRange]
    add_rep: Opt[Repeat]

    query_range: Opt[TimeRange]
    query_dtoff: Opt[Repeat]
    """
    we will use this as a fixed offset, not as a repetition
    """

    @staticmethod
    def usage(args):
        print(f"""usage for {args[0]}:
            query <TIME RANGE> [+<N><T>] (date offset)
            add <TITLE> <TIME RANGE> [+<N><T>] (repetition)
            list""")

    @staticmethod
    def get_type(args):
        if len(args)<2:
            Args.usage(args)
            exit(1)
        match args[1]:
            case "query":
                return Args.Type.QUERY
            case "add":
                return Args.Type.ADD
            case "list":
                return Args.Type.LIST
            case _:
                Args.usage(args)
                exit(1)

    def get_add_args(self):
        """
        parse args if argtype is `add`
        """
        self.add_title = self.args[2]
        time_parts = [self.args[3]]
        for item in self.args[4:]:
            if item.startswith("+"):
                self.add_rep = Repeat.from_str(item)
            else:
                time_parts += [item]
        self.add_range = TimeRange.from_str(" ".join(time_parts))

    def get_query_args(self):
        parts = []
        for item in self.args[2:]:
            if item.startswith("+"):
                self.query_dtoff = Repeat.from_str(item)
            else:
                parts.append(item)
        self.query_range = TimeRange.from_str(" ".join(parts))

    def __init__(self, args, typ: Type):
        """dont use"""

        self.args = args
        self.typ = typ
        self.add_title = None
        self.add_range = None
        self.add_rep = None
        self.query_range = None
        self.query_dtoff = None

    @classmethod
    def parse(cls, args):
        """what to use"""
        typ = Args.get_type(args)
        ar = cls(args, typ)
        match ar.typ:
            case cls.Type.QUERY:
                ar.get_query_args()
            case cls.Type.ADD:
                ar.get_add_args()
        return ar

    def to_string(self):
        print(dir(self.__dict__))
