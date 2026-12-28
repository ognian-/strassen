"""Exact late-choice prices for rational, integral and one-loss integral clients."""

from collections import Counter
from tempfile import TemporaryDirectory

from sympy import Matrix

from ..fiftysix import highroute as hr
from ..fiftysix._signed import setup
from ..fortyseven.common import get, past
from ._queries import batch
from .warning import certify, robust

REQUIRES = ("warning", "insured")
COMBINED = (
    0,
    1,
    3,
    2,
    3,
    4,
    11,
    10,
    9,
    1,
    2,
    3,
    2,
    3,
    10,
    9,
    10,
    11,
    10,
    9,
    10,
    11,
    10,
    2,
    3,
    8,
    9,
    1,
    10,
    2,
    1,
    10,
    9,
    2,
    3,
)


def canonical(w):
    # This is used only on prefixes of five distinct edges. Every
    # intermediate order here is below the cap even without any descents.
    prefix = w[:5]
    assert len(set(prefix)) == 5 and len(set(w)) == 9
    best = None
    for s in (1, -1):
        for a in range(16):
            p = [(s * x + a) % 16 for x in prefix]
            cuts = 65535 - sum(1 << ((s * j + a) % 16) for j in set(w))
            orders = tuple(
                sorted(
                    (i, j)
                    for k, i in enumerate(p)
                    for j in p[k + 1 :]
                    if (i - j) % 16 in (1, 8, 15)
                )
            )
            key = tuple(sorted(p)), orders, cuts
            if best is None or key < best:
                best = key
    return best


def inputs_for_five():
    rows = setup(8)[3]
    words = hr.complete_orders(past(56, "highroute")["census"]["roots"], rows)
    norm = Counter(canonical(w) for w in words)
    assert len(words) == 384 and len(norm) == 1
    w = words[0]
    cuts = 65535 - sum(1 << i for i in set(w))
    return rows, words, [(w, cuts)]


def finish(rows, words, inputs, reports):
    q = words[0]
    assert q[:4] == COMBINED[:4] and 15 not in q
    v = hr.trail(q, rows, 13)[0]
    assert abs(int(Matrix([a for a in v if any(a)]).det(method="domain-ge"))) == 2
    z = certify(rows, [COMBINED[:33]])
    assert z and robust(rows, [COMBINED])
    old = get("warning", inputs)
    assert len(old["robust"]) == 35 and len(old["ordinary"][0]) == 33
    assert get("insured", inputs)
    [(entry, hits)] = reports
    assert entry[:4] == [5, 35, 1, 1] and not hits and entry[-1] == "complete"
    raw = Counter(w[:5] for w in words)
    return {
        "prefixes": [[s, n] for s, n in sorted(raw.items())],
        "class": canonical(q),
        "excluded": entry,
        "Q": q,
        "Z": z,
        "protected": COMBINED,
        "common": 4,
        "price": [int(k > 4) for k in range(33)],
    }


def run(times, inputs):
    rows, words, sources = inputs_for_five()
    with TemporaryDirectory() as folder:
        reports = list(batch(folder, sources, [(5, 35, 0, 13, 3_000_000_000, 40)]))
    return finish(rows, words, inputs, reports)
