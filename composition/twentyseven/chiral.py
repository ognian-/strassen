"""Cyclic currents, trace quotients and three-strand averages."""

import json
from collections import Counter
from functools import cache
from time import perf_counter

from ..twentysix import chiral as prior
from ..twentysix import knots
from .common import XXIV, get

old = prior.old
jones = prior.jones
ALPHABET = (1, 2, -1, -2)
MARKERS = (old.SIGNED, old.D)
NAMES = ("", "a", "b", "ab", "ba", "aba")
MARK = 3
REP = {"a": ((1,), (-2, -1)), "b": ((-1, -2), (2,))}


def inverse(w):
    return tuple(-i for i in reversed(w))


def reduced(w):
    out = []
    for x in w:
        if out and x == -out[-1]:
            out.pop()
        else:
            out.append(x)
    return tuple(out)


@cache
def image(name, letter):
    if abs(letter) == MARK or not name:
        return (letter,)
    if letter < 0:
        return inverse(image(name, -letter))
    return reduced(tuple(x for h in REP[name[-1]][letter - 1] for x in image(name[:-1], h)))


def action(name, w):
    return tuple(x for h in w for x in image(name, h))


def art(w):
    return "".join({1: "aa", 2: "bb", -1: "AA", -2: "BB"}[x] for x in w)


def verify():
    reps = {}
    for name in NAMES:
        M = knots.matrix(name)
        reps[name] = []
        for h in ALPHABET:
            w = image(name, h)
            a = knots.mul(knots.mul(M, knots.matrix(art((h,)))), knots.inv(M))
            b = knots.matrix(art(w))
            assert a == b or a == tuple(-t for t in b)
            reps[name].append([w, int(a != b)])
    return reps


def mark(w, pos):
    return w[:pos] + (MARK,) + w[pos:] if pos >= 0 else w


def rotations(w):
    return [w[i:] + w[:i] for i in range(len(w))]


def cyclic(w):
    return min(rotations(w), default=())


def coefficients(w, names, trace):
    out = Counter()
    for name in names:
        for m, c in knots.magnus(action(name, w), 3).items():
            out[cyclic(m) if trace else m] += c
    return {k: x for k, x in out.items() if x}


def contrast(u, v, names, trace):
    a, b = [coefficients(w, names, trace) for w in (u, v)]
    return min(
        (
            [len(k), k, a.get(k, 0), b.get(k, 0)]
            for k in a.keys() | b.keys()
            if a.get(k) != b.get(k)
        ),
        default=None,
    )


def compare(u, v):
    return [contrast(u, v, names, trace) for names in (("",), NAMES) for trace in (False, True)]


@cache
def step(D, first, x):
    W = D if x == MARK else old.matrices(3, D)[ALPHABET.index(x)]
    return old.bracket(3, first, W) if first else W


def value(D, w):
    v = None
    for x in w:
        v = step(D, v, x)
        if not any(v):
            return 0
    return v[2]


def current(D, w, pos, names):
    x = mark(w, pos)
    return sum(value(D, action(name, x)) for name in names)


def reading(w):
    return [
        [
            D[0],
            p,
            current(D, w, p, ("",)),
            sum(current(D, v, p, ("",)) for v in rotations(w)),
            current(D, w, p, NAMES),
            sum(current(D, v, p, NAMES) for v in rotations(w)),
        ]
        for D in MARKERS
        for p in range(-1, len(w) + 1)
    ]


def basing():
    controls = knots.descent()
    assert json.loads(json.dumps(controls)) == get("knots")["descent"]
    w = (1, 2, -1, -2)
    out = []
    for label, (v, test) in controls["basing"].items():
        assert reduced(action(label, w)) == reduced(v)
        out.append((label, w, tuple(v)))
        out.append((label + " reduced", tuple(v), reduced(v)))
    out.extend([("cyclic", (1, 2), (2, 1)), ("cyclic commutator", w, w[1:] + w[:1])])
    data = []
    for tag, u, v in out:
        x = compare(u, v)
        assert x[-1] is None
        scans = []
        for z in (u, v):
            code = reading(z)
            bill = [(len(z), sum(len(action(name, z)) for name in NAMES))]
            scans.append(dict(word=z, code=code, bill=bill[0]))
        pos = [compare(mark(u, i), mark(v, i)) for i in range(min(len(u), len(v)) + 1)]
        data.append(dict(label=tag, bare=x, marked=pos, words=scans))
    checks = []
    # Here 1,2,3 stand for three Artin generators, not the two pure squares and marker.
    for s, d in controls["stabilizations"]:
        x = tuple({"a": 1, "b": 2, "A": -1, "B": -2}[i] for i in s)
        for sign in (-1, 1):
            checks.append([s, d, sign, contrast(x, (*x, 3 * sign), ("",), True)])
    assert all(v[-1][0] == 1 for v in checks)
    relation = contrast((1, 2, 1), (2, 1, 2), ("",), True)
    assert relation[0] == 1
    return dict(pairs=data, checks=checks, relation=relation)


def rotate(i, t):
    return ((i >> t) | (i << (8 - t))) & 255


def records(probes):
    data = []
    for sign, a, b, pos, f, even, odd in probes:
        D = MARKERS[sign > 0]
        A, B = ALPHABET[a], ALPHABET[b]
        words = [tuple(B if w >> i & 1 else A for i in range(8)) for w in range(256)]
        assert [current(D, w, pos, ("",)) for w in words] == f
        prices = [sum(len(image(name, x)) for name in NAMES) for x in (A, B)]
        panel = [
            (8 + (pos >= 0), f),
            (8 * max(prices) + len(NAMES) * (pos >= 0), [current(D, w, pos, NAMES) for w in words]),
        ]
        for k, (price, z) in enumerate(panel):
            cyc = [sum(z[rotate(w, t)] for t in range(8)) for w in range(256)]
            assert all(cyc[i] == cyc[rotate(i, 1)] for i in range(256))
            for repeat, v in ((1, z), (8, cyc)):
                m, n = [sum(x for i, x in enumerate(v) if i.bit_count() % 2 == s) for s in (0, 1)]
                if not k:
                    assert (m, n) == (repeat * even, repeat * odd)
                data.append([k, repeat, sign, a, b, pos, repeat * price, m, n, v])
    return data


def evaluate(info, oldpanel, data):
    charges = Counter(dict(zip(jones.LETTERS, oldpanel["weights"])))
    family = [
        Counter(i for i in range(256) if i.bit_count() % 2 == s) + charges + Counter({32: e})
        for e in (0, 1)
        for s in (0, 1)
    ]
    row = {}
    for law in (2, 3):
        lawdata = {}
        for mask in range(1, 16):
            ids = [i for i in range(4) if mask >> i & 1]
            weights = sum((family[i] for i in ids), Counter())
            value, order, ties = jones.optimize(info, law, weights)
            fees = [jones.price(info, law, family[i], order) for i in ids]
            delta = value - sum(lawdata[str(1 << i)][0] for i in ids) if len(ids) > 1 else 0
            assert sum(fees) == value and delta >= 0
            lawdata[str(mask)] = [value, order, ties, delta]
        for e in range(2):
            test = oldpanel["outcome"][f"{law}/{e}"]
            assert test[:3] == [lawdata[str(i << (2 * e))][:3] for i in (1, 2, 3)]
        row[str(law)] = lawdata
    examples = {}
    tests = []
    for k, r, sign, a, b, p, c, m, n, v in data:
        base = sum(v[i % 256] * z for i, z in charges.items())
        readings = [base + t + e * v[32] for e in (0, 1) for t in (m, n)]
        masks = sorted({sum(1 << i for i, x in enumerate(readings) if x == t) for t in readings})
        regrets = [max(law[str(S)][3] for S in masks) for law in row.values()]
        flags = [int(m != n), int(not any(regrets)), int(len(masks) == 4)]
        size = max(abs(x).bit_length() + 1 for x in readings)
        tests.append([k, r, sign, a, b, p, c, readings, size, masks, regrets])
        rec = examples.setdefault(f"{k}/{r}", dict(total=[0, 0, 0], marked=[0, 0, 0], best={}))
        for i, z in enumerate(flags):
            rec["total"][i] += z
            rec["marked"][i] += int(p >= 0) * z
            if z:
                score = [c, size, sign, a, b, p, readings]
                oldbest = rec["best"].get(str(i))
                if oldbest is None or score < oldbest:
                    rec["best"][str(i)] = score
    assert examples["0/1"]["total"][2] == oldpanel["exact"] == 4
    return dict(size=oldpanel["size"], actions=row, records=tests, stats=examples)


def run(times, inputs):
    t = perf_counter()
    oldpanel = get("chiral")
    assert json.loads(json.dumps(prior.run({}, inputs))) == oldpanel
    times["controls"] = perf_counter() - t
    t = perf_counter()
    reps = verify()
    pairs = basing()
    times["braid"] = perf_counter() - t
    t = perf_counter()
    data = records(prior.parity_probes())
    letter = get("common_order", XXIV)["compact"]["extra"]
    info = jones.batch([jones.row(i) for i in range(256)] + [letter])
    result = [evaluate(info, q, data) for q in oldpanel["orders"]]
    times["orders"] = perf_counter() - t
    return dict(action=reps, braid=pairs, orders=result)
