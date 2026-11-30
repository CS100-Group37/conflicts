import json
from dataclasses import asdict
from datetime import date, datetime


def json_default(o):
    if isinstance(o, (datetime, date)):
        return o.isoformat()
    raise TypeError(f"{type(o).__name__} is not JSON serializable")


def _pj(cls, o):
    if getattr(cls, "_post_json", None) is not None:
        o._post_json()


def Json(cls: type) -> type:
    """
    attribute macro to provide a simple JSON implementation. for advanced behavior, implement the `_post_json()` method.
    """

    def as_json(self):
        return json.dumps(asdict(self), default=json_default)

    @classmethod
    def from_json(cls, x):
        o = cls(**json.loads(x))
        _pj(cls, o)
        return o

    @classmethod
    def from_dict(cls, d):
        o = cls(**d)
        _pj(cls, o)
        return o

    cls.as_json = as_json
    cls.from_json = from_json
    cls.from_dict = from_dict

    return cls
