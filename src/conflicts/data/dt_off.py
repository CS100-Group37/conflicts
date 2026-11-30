from dataclasses import dataclass
from enum import StrEnum
import json

from .as_json import Json

@Json
@dataclass
class Repeat:
    class Type(StrEnum):
        DAILY = "d"
        WEEKLY = "w"
        MONTHLY = "m"
        YEARLY = "y"

        def to_string(self):
            match self:
                case Repeat.Type.DAILY: return "d"
                case Repeat.Type.WEEKLY: return "w"
                case Repeat.Type.MONTHLY: return "m"
                case Repeat.Type.YEARLY: return "y"

        @classmethod
        def from_string(cls, s) -> Repeat.Type:
            match s:
                case "d": return cls.DAILY
                case "w": return cls.WEEKLY
                case "m": return cls.MONTHLY
                case "y": return cls.YEARLY
                case _: raise ValueError(f"invalid repetition type: {s}")

    num: int
    typ: Repeat.Type
    
    def to_str(self):
        if self.num==1:
            match self.typ:
                case Repeat.Type.DAILY:
                   return  "daily"

                case Repeat.Type.WEEKLY:
                   return  "weekly"

                case Repeat.Type.MONTHLY:
                   return  "monthly"

                case Repeat.Type.YEARLY:
                   return  "annually"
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

#    def as_json(self):
#        d = self.__dict__
#        d["typ"] =  d["typ"].to_string()
#        return json.dumps(d)
#
#    @classmethod
#    def from_json(cls, s):
#        j = json.loads(s)
#        if "num" not in j or "typ" not in j: 
#            return None
#        return Repeat(**{
#            "num": j["num"],
#            "typ": RepType.from_string(j["typ"])
#        })
        

    @classmethod
    def from_str(cls, s):
        p = 0
        
        num = int(n) if (n := s[1:-1]) != "" else 1
        typ = Repeat.Type.from_string(s[-1])

        return cls(num, typ)

