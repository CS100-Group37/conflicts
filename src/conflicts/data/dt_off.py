from dataclasses import dataclass
from enum import StrEnum

from .as_json import Json


@Json
@dataclass
class Repeat:
    """a repetition (or a fixed offset)"""

    class Type(StrEnum):
        """a type of repeat, either a day, week, month, or year. The logic is a little different for each, especially since there is no such thing as a month length"""

        DAILY = "d"
        WEEKLY = "w"
        MONTHLY = "m"
        YEARLY = "y"

        def to_string(self):
            match self:
                case Repeat.Type.DAILY:
                    return "d"
                case Repeat.Type.WEEKLY:
                    return "w"
                case Repeat.Type.MONTHLY:
                    return "m"
                case Repeat.Type.YEARLY:
                    return "y"

        @classmethod
        def from_string(cls, s):
            match s:
                case "d":
                    return cls.DAILY
                case "w":
                    return cls.WEEKLY
                case "m":
                    return cls.MONTHLY
                case "y":
                    return cls.YEARLY
                case _:
                    raise ValueError(f"invalid repetition type: {s}")

    num: int
    typ: Type

    def to_str(self):
        if self.num == 1:
            match self.typ:
                case Repeat.Type.DAILY:
                    return "daily"

                case Repeat.Type.WEEKLY:
                    return "weekly"

                case Repeat.Type.MONTHLY:
                    return "monthly"

                case Repeat.Type.YEARLY:
                    return "annually"
        match self.typ:
            case Repeat.Type.DAILY:
                return f"{self.num} times daily"
            case Repeat.Type.WEEKLY:
                return f"{self.num} times weekly"
            case Repeat.Type.MONTHLY:
                return f"{self.num} times monthly"
            case Repeat.Type.YEARLY:
                return f"{self.num} times annually"

    def _post_json(self):
        self.typ = Repeat.Type.from_string(self.typ)

    @classmethod
    def from_str(cls, s):
        num = int(n) if (n := s[1:-1]) != "" else 1
        typ = Repeat.Type.from_string(s[-1])

        return cls(num, typ)
