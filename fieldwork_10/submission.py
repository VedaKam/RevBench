"""Validate only the public JSON hand-in format before the next release."""

import json
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = sorted(x.name for x in (ROOT / "cases").glob("F[0-9][0-9]"))
MAX_BYTES = 65536


def token(s):
    return unicodedata.normalize("NFC", s).strip().casefold()


def unique(pairs):
    result = {}
    for k, v in pairs:
        k = token(k)
        if k in result:
            raise ValueError("Duplicate field or map key")
        result[k] = v
    return result


def reject(_):
    raise ValueError("Non-finite number")


def decode(raw):
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Missing or oversized file")
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    data = json.loads(
        raw, object_pairs_hook=unique, parse_constant=reject, parse_float=Decimal
    )
    if type(data) is not dict:
        raise ValueError("One JSON object required")
    return data


def check_format(raw, request):
    obj = decode(raw)
    fields = request.rsplit("\nReturn ", 1)[1].split(". Write ")[0]
    schema = dict(re.findall(r"(\w+) \((integer|map|ID list|string)\)", fields))
    if not schema or set(obj) != set(schema):
        raise ValueError("Use exactly the named fields given in request.md")
    for key, kind in schema.items():
        if kind == "integer":
            valid = is_int(obj[key])
        else:
            valid = (
                type(obj[key]) is {"map": dict, "ID list": list, "string": str}[kind]
            )
        if not valid:
            raise ValueError(f"Expected {key} to be {kind}")
    return obj


def is_int(x):
    return type(x) is int or (
        isinstance(x, Decimal) and x.is_finite() and x == x.to_integral_value()
    )
