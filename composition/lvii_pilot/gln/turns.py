"""Physical turn witnesses, Niven addresses and a joint character observable."""

import json
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path

from ...fiftyseven.turncube import materialize
from ...fiftyseven.turngirth import trails
from ...liv_pilot.frames import START, change
from ..niven import mirror
from ..niven_precision import POINTS, read

BOARD = Path(__file__).resolve().parents[3] / "artifacts/campaign57/turngirth.json"
DIGEST = "54be029bccfe8010bada31da78ba570daa96f59b7a5116ee994af6b4fc1cf7ca"
HIGH = (15, 33, 55)


def addresses():
    def bit(n, a):
        # The principal value is the smaller of two reciprocal readings.
        return int(read(n, a) != read(n, 1))

    out = {a: tuple(bit(n, a) for n in HIGH) for a in POINTS}
    for a, b in product(POINTS, repeat=2):
        w = tuple(x ^ y for x, y in zip(out[a], out[b], strict=True))
        assert w == out[mirror(24, a * b)]
    assert all(v[0] ^ v[1] == v[2] for v in out.values())
    assert len(set(out.values())) == 4 and out[5][2] == 1
    return out


def word(y):
    return "".join(map(str, y))


def mask(b, w, t):
    return tuple((v ^ (t if i == 2 else 0)) * w[i] for i, v in enumerate(b))


def stats(hist):
    total = sum(hist.values())

    def joint(ix):
        return F(sum(n for s, n in hist.items() if all(s[j] == "1" for j in ix)), total)

    means = [joint([j]) for j in range(3)]
    p = prod(means)
    pairs = [joint([i, j]) - means[i] * means[j] for i, j in combinations(range(3), 2)]
    triple = (
        joint(range(3))
        - p
        - sum(x * y for x, y in zip(means, reversed(pairs), strict=True))
    )
    ok = max(means) <= F(1, 2) and not any(pairs) and abs(triple) == p
    return {
        "size": total,
        "table": hist,
        "means": list(map(str, means)),
        "pair_covariances": list(map(str, pairs)),
        "cumulant": str(triple),
        "fits": ok,
    }


def forecast(mode, j, prev):
    return change(mode, (prev, 0) if prev else START, j)[1]


def physical(d):
    # Ordered by visits along the actual sentinel-rooted Euler trail.
    mode, names, targets = d["mode"], d["active"], d["choices"]
    board = list(trails(tuple(d["input"])))
    direct = list(materialize(board, names, mode))
    addr = {v: a for a, v in addresses().items()}
    laws = [Counter(), Counter()]
    found = []
    visits = set()
    for trail in board:
        s = (0, *trail, 0)
        obs = [
            [
                (forecast(mode, j, s[i - 1]), s[i + 1])
                for i in range(1, len(s) - 1)
                if s[i] == j
            ]
            for j in names
        ]
        assert all(len(q) == 2 for q in obs)
        f = []
        g = []
        for q, (alpha, beta) in zip(obs, targets, strict=True):
            for ix, y, dest in [(0, alpha, f), (1, beta, g)]:
                (h,) = (k for k, p in enumerate(q) if p[ix] == y)
                dest.append(h)
        b = tuple(int(i == j) for i, j in zip(f, g, strict=True))
        a = addr[b]
        assert {q[0] for q in obs[2]} == {3, 5}
        found.append(
            {
                "word": word(trail),
                "address": a,
                "bits": word(b),
                "forecast_slots": word(f),
                "outcome_slots": word(g),
            }
        )
        for choice in product((0, 1), repeat=3):
            w = tuple(int(i == j) for i, j in zip(choice, f, strict=True))
            visits.add((a, w))
            for t in (0, 1):
                y = []
                for i, (pred, real) in enumerate(targets):
                    k = choice[i]
                    if t and i == 2:
                        pred = 5
                        k = 1 - k
                    y.append(int(obs[i][k] == (pred, real)))
                assert tuple(y) == mask(b, w, t)
                laws[t][word(y)] += 1
    assert len(visits) == len(direct) == 32
    assert (
        laws[0]
        == d["binary"]
        == Counter(
            word(int(s == tuple(t)) for s, t in zip(row, targets, strict=True))
            for row in direct
        )
    )
    views = [stats(h) for h in laws]
    assert all(e["fits"] for e in views)
    assert [v["cumulant"] for v in views] == ["-1/64", "1/64"]
    return {"visits": len(visits), "mode": mode, "trails": found, "laws": views}


def probe(u, t):
    b = tuple((u >> j) & 1 for j in (0, 1))
    w = tuple((u >> j) & 1 for j in (2, 3, 4))
    return prod(4 * y - 1 for y in mask((*b, b[0] ^ b[1]), w, t))


def contrast(u):
    v = probe(u, 1) - probe(u, 0)
    assert not v % 2
    return v // 2


def character(h, u):
    return (-1) ** ((u & h).bit_count())


def walsh():
    allwords = range(32)
    histogram = Counter(map(contrast, allwords))
    spectrum = {
        h: sum(contrast(u) * character(h, u) for u in allwords) for h in allwords
    }
    coeffs = {h: c // 32 for h, c in spectrum.items() if c}
    assert coeffs[0] == 1 and Counter(coeffs.values()) == {-1: 9, 1: 9}
    for u in allwords:
        assert sum(c * character(h, u) for h, c in coeffs.items()) == contrast(u)
    shifts = [
        u for u in allwords if all(contrast(u ^ x) == contrast(x) for x in allwords)
    ]
    assert shifts == [0]
    return {"coefficients": coeffs, "stabilizer": shifts, "histogram": histogram}


def run():
    data = BOARD.read_bytes()
    assert sha256(data).hexdigest() == DIGEST
    examples = json.loads(data)["examples"]
    x, y = [physical(r[0]) for r in examples[:2]]
    assert x["laws"] == y["laws"]
    ctrl = [stats(r["binary"]) for r in examples[-1]]
    assert [q["fits"] for q in ctrl] == [False, True]
    return {
        "archive": DIGEST,
        "addresses": addresses(),
        "boards": [x, y],
        "exterior": ctrl,
        "walsh": walsh(),
    }
