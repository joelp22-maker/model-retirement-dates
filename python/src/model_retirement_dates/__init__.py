"""When a model stops answering, keyed the way litellm names models.

The keys are litellm's own, provider prefix and all: ``gpt-4o`` and
``azure/gpt-4o`` are different rows, because OpenAI and Azure retire the same
model on different days. Every row carries the vendor page the date was read
from and the sentence it was read from; ``quote_states_the_date`` says whether
that sentence states the date itself.

    >>> from model_retirement_dates import retirement
    >>> r = retirement("azure/gpt-4o")
    >>> r["retirement_date"]
    '2027-04-14'
    >>> [v["model_version"] for v in r["versions"]]
    ['2024-11-20', '2024-08-06', '2024-05-13']

A key that stands for several versions lists each one under ``versions`` with
its own date and quote. Its ``retirement_date`` is the newest version's, or
``None`` with ``retirement_date_note`` where the newest version's date is not
held: check for ``None`` before using the date.

``lifecycle_status`` is "Retired" once the date has passed on the day you ask;
before that it is the vendor's own word, which is always kept in
``lifecycle_status_as_printed``.

Load this beside litellm's ``model_prices_and_context_window.json``, not
instead of it: it carries dates and evidence, no prices and no context windows.
"""
import copy as _copy
import datetime as _dt
import json as _json
import os as _os

__version__ = "0.1.1"
__all__ = ["retirement", "has", "keys", "all_models", "check", "disagreements",
           "only_here", "no_single_date", "MODELS", "COUNTS", "COVERAGE",
           "KEY_SPACE", "BUILT"]

_HERE = _os.path.dirname(_os.path.abspath(__file__))
with open(_os.path.join(_HERE, "model-retirement-dates.json")) as _fh:
    _DATA = _json.load(_fh)

MODELS = _DATA["models"]
COUNTS = _DATA["counts"]
COVERAGE = _DATA.get("coverage", {})
KEY_SPACE = _DATA["key_space"]
SOURCE_OF_DATES = _DATA["source_of_dates"]
BUILT = _DATA.get("built")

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


def _today():
    return _dt.datetime.now(_dt.timezone.utc).date().isoformat()


def _status(row, as_of):
    """The vendor's word until the date has passed; "Retired" after it."""
    date = row.get("retirement_date")
    if date and date < as_of:
        return "Retired"
    return row.get("lifecycle_status_as_printed")


def retirement(key, as_of=None):
    """One model's retirement, or None if no record is held for that key.

    ``lifecycle_status`` is worked out for ``as_of`` (today, UTC, by default).
    ``retirement_date`` is None for a key that stands for several versions
    where the newest version's date is not held; ``retirement_date_note`` says
    why and ``versions`` lists what is held.
    """
    k = _canonical(key)
    if k is None:
        return None
    as_of = as_of or _today()
    out = {"key": k}
    out.update(_copy.deepcopy(MODELS[k]))
    out["lifecycle_status"] = _status(out, as_of)
    for group in ("versions", "records"):
        for v in out.get(group) or []:
            v["lifecycle_status"] = _status(v, as_of)
    out["status_as_of"] = as_of
    return out


def has(key):
    return _canonical(key) is not None


def keys():
    return list(MODELS)


def all_models(as_of=None):
    return [retirement(k, as_of) for k in MODELS]


def _days(from_iso, to_iso):
    a = _dt.date(*(int(x) for x in from_iso.split("-")))
    b = _dt.date(*(int(x) for x in to_iso.split("-")))
    return (b - a).days


def check(model_keys, as_of=None, within_days=90):
    """The models you call, answered: which are already switched off, which go
    within ``within_days`` days, which are later, which stand for several
    versions with no single date held (``no_single_date``), and which no
    record covers (``unknown``)."""
    as_of = as_of or _today()
    out = {"as_of": as_of, "within_days": within_days,
           "retired": [], "retiring": [], "later": [], "no_single_date": [],
           "unknown": []}
    for key in model_keys or []:
        r = retirement(key, as_of)
        if r is None:
            out["unknown"].append(str(key))
            continue
        row = {"asked": str(key)}
        if r["retirement_date"] is None:
            row["days_left"] = None
            row.update(r)
            out["no_single_date"].append(row)
            continue
        left = _days(as_of, r["retirement_date"])
        row["days_left"] = left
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
    """The keys we date that litellm carries with no deprecation_date of its own."""
    return [r for r in all_models()
            if r["retirement_date"] and not r["litellm_deprecation_date"]]


def no_single_date():
    """The keys that stand for several versions where no single date is held."""
    return [r for r in all_models() if r["retirement_date"] is None]
