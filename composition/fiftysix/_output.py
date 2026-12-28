"""Campaigns IVb, VI and XXVIII serialization without their experiment imports."""

import json
import re
from fractions import Fraction


def _encode(x):
    if isinstance(x, Fraction):
        return str(x)
    raise TypeError(type(x).__name__)


def report_json(result):
    """Keep short wire vectors and candidate records on one line for review."""

    def layout(value, indent):
        flat = json.dumps(value)
        if len(flat) <= 200 or not isinstance(value, (list, dict)):
            return flat
        pad = indent + "  "
        if isinstance(value, dict):
            lines = [
                json.dumps(key) + ": " + layout(item, pad)
                for key, item in value.items()
            ]
            left, right = "{", "}"
        else:
            lines = [layout(item, pad) for item in value]
            left, right = "[", "]"
        return left + "\n" + pad + (",\n" + pad).join(lines) + "\n" + indent + right

    return layout(json.loads(json.dumps(result, default=_encode)), "")


def render(report):
    """Wrap long arrays of decimal masks without changing the array shape."""

    def wrap(match):
        margin = match.group(1)
        values = match.group(0).strip().split()
        return "\n".join(
            margin + " ".join(values[i : i + 16]) for i in range(0, len(values), 16)
        )

    return re.sub(r"(?m)^( +)\d+,?(?:\n\1\d+,?){20,}$", wrap, report_json(report))
