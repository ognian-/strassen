"""Cyclic Magnus readings at degree four and the cost of retaining a marked place."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations
from math import comb
from time import perf_counter

from ..twentyseven import chiral as old
from ..twentyseven import fibres
from .common import ARCHIVE, get


def cyclic(w):
    return old.cyclic(w)


def traces(word, names, mark=0):
    out = Counter()
    for name in names:
        w = old.action(name, word)
        for t, c in old.knots.magnus(w, 4).items():
            if t and (not mark or 2 in t):
                out[cyclic(t)] += c
    return {t: c for t, c in out.items() if c}


@cache
def readers():
    # A single marked generator M may be inserted at a chosen position.
    # Rotate the output monomials, not the physical record at input.
    rows = []
    for a, b in permutations(old.ALPHABET, 2):
        words = [tuple(b if i >> j & 1 else a for j in range(8)) for i in range(256)]
        for k, names in enumerate((("",), old.NAMES)):
            for marked in (0, 1):
                # Compute every marked rotation by rotating the mask. In the
                # trace a rotation of the product does not change its value.
                vals = [traces((3,) + w if marked else w, names, marked) for w in words]
                keys = sorted({t for v in vals for t in v}, key=lambda t: (len(t), t))
                for t in keys:
                    f = [v.get(t, 0) for v in vals]
                    if len(set(f)) < 2:
                        continue
                    for p in range(8) if marked else (-1,):
                        g = (
                            tuple(f[old.rotate(i, p)] for i in range(256))
                            if marked
                            else tuple(f)
                        )
                        rows.append(
                            ((a, b, k, p, t), (64 if k else 8) + marked * len(names), g)
                        )
    return rows


def discrepancy(u, v, names):
    x, y = traces(u, names), traces(v, names)
    return [
        [t, x.get(t, 0), y.get(t, 0)]
        for t in sorted(x.keys() | y.keys(), key=lambda z: (len(z), z))
        if x.get(t) != y.get(t)
    ]


def braid():
    p = get("chiral")["braid"]
    assert json.loads(json.dumps(old.basing())) == p
    out = []
    for h in p["pairs"]:
        u, v = (tuple(t["word"]) for t in h["words"])
        observations = []
        namesets = (("",), old.NAMES)
        for i in range(-1, min(len(u), len(v)) + 1):
            trials = []
            for names in namesets:
                s, t = old.mark(u, i), old.mark(v, i)
                d = discrepancy(s, t, names)
                if i == -1:
                    assert not d
                former = h["bare"] if i == -1 else h["marked"][i]
                f = former[1 if names == ("",) else 3]
                if f is None:
                    assert all(len(z[0]) == 4 for z in d)
                else:
                    assert json.loads(json.dumps(d[0])) == f[1:]
                trials.append(
                    [
                        sum(len(old.action(name, s)) for name in names),
                        sum(len(old.action(name, t)) for name in names),
                        d,
                    ]
                )
            observations.append([i, trials])
        out.append([h["label"], u, v, observations])
    # Test the free trace separately on the Artin alphabet.
    stabilization = []
    for s, c, sign, q in p["checks"]:
        x = tuple({"a": 1, "b": 2, "A": -1, "B": -2}[i] for i in s)
        d = discrepancy(x, (*x, 3 * sign), ("",))
        assert d and len(d[0][0]) == 1
        stabilization.append([s, c, sign, d])
    relation = discrepancy((1, 2, 1), (2, 1, 2), ("",))
    assert relation[0] == [(0,), 2, 1]
    commutator = []
    for names in (("",), old.NAMES):
        w = (1, 2, -1, -2)
        d = discrepancy(w, (), names)
        assert d and all(len(t[0]) == 4 for t in d)
        commutator.append(d)
    return {
        "pairs": out,
        "stabilization": stabilization,
        "relation": relation,
        "commutator": commutator,
    }


def records():
    trials = get("equality")["trials"]
    rows = get("phase")["probe"]["records"]
    assert len(trials) == 3 and list(map(len, rows)) == [48, 48]
    out = []
    for i, (tag, cost, f) in enumerate(readers()):
        a, b, k, p, t = tag
        sums = [sum(f[j] for j in range(256) if j.bit_count() % 2 == s) for s in (0, 1)]
        assert sums[0] == sums[1]
        scores = []
        for w, valid, result in trials:
            x = sum(f[j % 256] * z for j, z in zip(fibres.LETTERS, w, strict=True))
            scores.extend(x + y + e * f[32] for e in (0, 1) for y in sums)
        if p < 0:
            assert len(set(scores[::4])) == 1
            assert all(f[j] == f[old.rotate(j, 1)] for j in range(256))
        else:
            assert 2 in t
            # Include every insertion position literally on independent masks.
            for j in (0, 1, 3, 7, 32, 93, 255):
                w = tuple(b if j >> q & 1 else a for q in range(8))
                x = traces(old.mark(w, p), old.NAMES if k else ("",))
                assert f[j] == x.get(t, 0)
        windows = [sum(f[j] for j in R) for R in rows]
        out.append([tag, cost, scores, windows])
    return out


def evaluate(rows):
    # Minimum fee to separate all required pairs by a fixed list of scalar probes.
    prev = get("fibres")
    choices = [(fee, values) for *_, fee, values in prev["rows"]]
    tasks = {**prev["labels"], "insertion": [i // 2 % 2 for i in range(12)]}
    result = {}
    for name, labs in tasks.items():
        pairs = [(i, j) for i, j in combinations(range(12), 2) if labs[i] != labs[j]]

        def summarize(columns, pairs=pairs):
            counts = Counter()
            unique = {}
            target = (1 << len(pairs)) - 1
            reached = 0
            for i, (fee, v) in enumerate(columns):
                mask = sum(int(v[j] != v[k]) << h for h, (j, k) in enumerate(pairs))
                counts[fee] += int(mask == target)
                reached |= mask
                if mask:
                    unique[mask] = min((fee, i), unique.get(mask, (fee, i)))
            dp = {0: (0, ())}
            for m, (fee, i) in unique.items():
                for x, (a, p) in list(dp.items()):
                    z = (a + fee, p + (i,))
                    if x | m not in dp or dp[x | m] > z:
                        dp[x | m] = z
            return {
                "counts": sorted(counts.items()),
                "optimum": dp.get(target),
                "unseen": [p for i, p in enumerate(pairs) if not reached >> i & 1],
                "states": len(dp),
            }

        c = [(fee, v) for t, fee, v, w in rows]
        only = summarize(c)
        both = summarize(choices + c)
        cyc = summarize([h for h, r in zip(c, rows) if r[0][3] < 0])
        if name in prev["labels"]:
            assert (
                json.loads(json.dumps(summarize(choices)["optimum"]))
                == prev["profiles"][name]["minimum"]
            )
        result[name] = {"magnus": only, "combined": both, "unmarked": cyc}
    return result


def thresholds():
    """Post hoc checks at the first possible parity degrees, outside readers()."""
    trials = get("equality")["trials"]
    windows = get("phase")["probe"]["records"]
    out = []
    for marked in (0, 1):
        coeff = []
        t = ((2,) if marked else ()) + (1,) + (0,) * 7
        orbit = {t[p:] + t[:p] for p in range(len(t))}
        for i in range(256):
            bits = [(i >> j) & 1 for j in range(8)]
            w = tuple(2 if x else -1 if marked else 1 for x in bits)
            if marked:
                w = (3,) + w
                score = -sum(
                    comb(bits[p + 1 :].count(0) + 6, 7) for p, x in enumerate(bits) if x
                )
            else:
                score = int(sum(bits) == 1)
            series = old.knots.magnus(w, len(t))
            assert score == sum(series.get(q, 0) for q in orbit)
            coeff.append(score)
        parity = [
            sum(f for n, f in enumerate(coeff) if n.bit_count() % 2 == s)
            for s in (0, 1)
        ]
        assert parity[0] - parity[1] == (1 if marked else -8)
        values = []
        for v, _, _ in trials:
            common = sum(
                coeff[i % 256] * z for i, z in zip(fibres.LETTERS, v, strict=True)
            )
            values.extend(common + x + e * coeff[32] for e in (0, 1) for x in parity)
        assert len(set(values)) == (12 if marked else 4)
        out.append(
            {
                "degree": len(t),
                "record_fee": 8 + marked,
                "parity": parity,
                "values": values,
                "windows": [sum(coeff[i] for i in w) for w in windows],
            }
        )
    return out


def run(times, inputs):
    begin = perf_counter()
    before = get("fibres")
    assert json.loads(json.dumps(fibres.run({}, ARCHIVE))) == before
    assert before["profiles"]["decision"]["counts"]["1/8"] == 108
    for goal in ("counts", "identity"):
        assert all(not before["profiles"][goal]["counts"][z] for z in ("0/8", "1/8"))
    times["controls"] = perf_counter() - begin
    start = perf_counter()
    proof = braid()
    times["braid"] = perf_counter() - start
    start = perf_counter()
    rows = records()
    price = evaluate(rows)
    counts = Counter()
    best = None
    for i, (tag, c, v, w) in enumerate(rows):
        if w[0] != w[1]:
            counts[(len(tag[-1]), c)] += 1
            best = min(best or (c, i, w), (c, i, w))
    times["orders"] = perf_counter() - start
    start = perf_counter()
    extra = thresholds()
    times["thresholds"] = perf_counter() - start
    return {
        "braid": proof,
        "counts": sorted(counts.items()),
        "best": best,
        "rows": rows,
        "prices": price,
        "thresholds": extra,
    }
