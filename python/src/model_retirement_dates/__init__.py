"""When a model stops answering, keyed the way litellm names models.

The keys are litellm's own, provider prefix and all: ``gpt-4o`` and
``azure/gpt-4o`` are different rows, because OpenAI and Azure retire the same
model on different days. Every row carries the vendor page the date was read
from and the sentence on that page that states it.

    >>> from model_retirement_dates import retirement
    >>> r = retirement("azure/gpt-4o")
    >>> r["retirement_date"]
    '2027-04-14'
    >>> r["source_url"]
    'https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule'

Load this beside litellm's ``model_prices_and_context_window.json``, not
instead of it: it carries dates and evidence, no prices and no context windows.
"""
import datetime as _dt
import json as _json
import os as _os

__version__ = "0.1.0"
__all__ = ["retirement", "has", "keys", "all_models", "check", "disagreements",
           "only_here", "MODELS", "COUNTS", "KEY_SPACE"]

_HERE = _os.path.dirname(_os.path.abspath(__file__))
with open(_os.path.join(_HERE, "model-retirement-dates.json")) as _fh:
    _DATA = _json.load(_fh)

MODELS = _DATA["models"]
COUNTS = _DATA["counts"]
KEY_SPACE = _DATA["key_space"]
SOURCE_OF_DATES = _DATA["source_of_dates"]

_LOWER = {}
for _k in MODELS:
    _LOWER[_k.lower()] = _k


def _canonical(key):
    if key is None:
        return None
    s = str(key).strip()
    if s in MODELS:
        return s
    return _LOWER.get(s.lower())


def retirement(key):
    """One model's retirement, or None if no record is held for that key."""
    k = _canonical(key)
    if k is None:
        return None
    out = {"key": k}
    out.update(MODELS[k])
    return out


def has(key):
    return _canonical(key) is not None


def keys():
    return list(MODELS)


def all_models():
    return [retirement(k) for k in MODELS]


def _days(from_iso, to_iso):
    a = _dt.date(*(int(x) for x in from_iso.split("-")))
    b = _dt.date(*(int(x) for x in to_iso.split("-")))
    return (b - a).days


def check(model_keys, as_of=None, within_days=90):
    """The models you call, answered: which are already switched off, which go
    within ``within_days`` days, and which no record covers."""
    as_of = as_of or _dt.date.today().isoformat()
    out = {"as_of": as_of, "within_days": within_days,
           "retired": [], "retiring": [], "later": [], "unknown": []}
    for key in model_keys or []:
        r = retirement(key)
        if r is None:
            out["unknown"].append(str(key))
            continue
        left = _days(as_of, r["retirement_date"])
        row = {"asked": str(key), "days_left": left}
        row.update(r)
        if left < 0:
            out["retired"].append(row)
        elif left <= within_days:
            out["retiring"].append(row)
        else:
            out["later"].append(row)
    for name in ("retired", "retiring", "later"):
        out[name].sort(key=lambda r: r["days_left"])
    return out


def disagreements():
    """The keys where litellm's own deprecation_date and ours are not the same day."""
    return [r for r in all_models() if r["agrees_with_litellm"] is False]


def only_here():
    """The keys litellm carries with no deprecation_date of its own."""
    return [r for r in all_models() if r["agrees_with_litellm"] is None]
