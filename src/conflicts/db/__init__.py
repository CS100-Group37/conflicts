"""
database functions
"""

import json
from dataclasses import asdict
from conflicts.data.as_json import json_default
from conflicts.data.event import Event


class Conn:
    """db connection. note that this is a simple json file."""

    p: str
    """file path"""

    def __init__(self, p: str):
        self.p = p

    def read(self) -> list[Event]:
        """read from file"""
        try:
            with open(self.p, "r", encoding="utf-8") as fp:
                data = json.load(fp)
                if not isinstance(data, list):
                    raise ValueError("JSON root is not a list")
                return [Event.from_dict(d) for d in data]
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            self.write([])
            return []


    def write(self, x: list[Event]) -> None:
        with open(self.p, "w", encoding="utf-8") as fp:
            json.dump([asdict(e) for e in x], fp, default=json_default)
