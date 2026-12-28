"""LVI. Exact seeded traffic at the three intermediate register widths."""

from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyfive import seedlookup as lv
from .idleclocks import P, ideals


def branch(k, e=False):
    W = {
        "a": 1,
        "b": 2,
        "d": 4,
        "e": 16,
        "f": 8,
        "h": 0,
        "k": 32,
        "m": 64,
        "o": 128,
        "i": 64,
        "l": 256,
        "n": 0,
        "g": 256,
        "j": 256,
    }
    if e:
        W.update(e=0, h=16, n=256)
    value = reduce(xor, (W[j] for j in k), 0)
    if ("i" if e else "m") in k and set(k) & set("ahk" if e else "aek"):
        value ^= 64
    return 12 if k == "bdfg" else value


def ten(k):
    W = {
        "a": 1,
        "c": 2,
        "b": 4,
        "d": 8,
        "e": 0,
        "f": 32,
        "h": 16,
        "k": 64,
        "m": 128,
        "o": 256,
        "i": 0,
        "l": 512,
        "n": 512,
        "g": 256,
        "j": 512,
    }
    z = reduce(xor, (W[j] for j in k), 2)
    if "o" in k and "c" in k:
        z ^= 256 ^ 2
    if k == "adfgk":
        z ^= 256 ^ 64
    if k in ("abefl", "aehlm"):
        z ^= 512
    return z


def eleven(k):
    W = {
        "a": 1,
        "c": 2,
        "b": 4,
        "d": 8,
        "e": 16,
        "f": 32,
        "h": 0,
        "k": 64,
        "m": 0,
        "o": 512,
        "i": 128,
        "l": 256,
        "n": 0,
        "g": 256,
        "j": 1024,
    }
    z = reduce(xor, (W[j] for j in k), 2)
    if "m" in k and "c" not in k and not set(k) & set("bk"):
        z ^= 512
    if k == "adefg":
        z ^= 272
    return z


def lower(z, T):
    """Savings relative to changing once for every letter other than z."""
    s = len(T)
    if not s:
        return 14 + {"h": 25, "e": 59, "k": 0}[z]
    save = 21 * s + 4 * len(set("ehk") & set(T))
    if z == "e":
        save += 3 if "a" in T else 4 * (5 - s) + 1
    if z == "h":
        save += 25
    return save


def prices():
    H, _, _ = ideals()
    roots = {x for x, v in P.items() if not v}
    answer = {}
    for z in "ehk":
        base = sum(len(w) - (z in w) for h in H for w in h)
        layers = []
        for i in range(7):
            layer = {
                "".join(t): base - lower(z, t)
                for t in combinations(sorted(roots - {z}), i)
            }
            best = min(layer.values())
            layers.append([best, [x for x, v in layer.items() if v == best]])
        answer[z] = [base, layers]
    return answer


def physical(g, L, R):
    """Verify all continuations behind the diagonal collapses in both charts."""
    names = dict(
        zip(
            "abcdefghijklmno", sorted({i for _, w, _ in g.H[4] for i in w}), strict=True
        )
    )
    records = []

    def walk(w):
        s = start
        for c in w:
            s = g.next[s][names[swap(c)]]
        return s

    for side, (start, swap) in enumerate([(L[""], lambda x: x), (R[""], lv.swap)]):
        for z, p in [("h", "m"), ("e", "i"), ("k", "o")]:
            for joint, other in [("dfg", "b"), ("bfj", "d")]:
                for t in sorted({other, "a", "e", "h", "k"} - {z}):
                    word = joint + t
                    assert walk(word + z + p) == walk(z + t + p + joint)
                    assert walk(z + t + joint) == walk(word + z)
                    assert walk(joint[:2] + z + p) == walk(z + p + joint[:2])
                    records.append([side, word, z + p])
        # Two skipped steps force the common special prefix on the other side.
        for zp, y in [("hm", "ko"), ("ko", "hm")]:
            for u in [y, "dfg", "bfj", "el"]:
                assert walk("a" + u + zp) == walk(zp[0] + "a" + zp[1] + u)
                assert walk("a" + u + zp[0]) == walk(zp[0] + "a" + u)
                assert walk(u[: 2 if len(u) == 3 else 1] + zp)
    return records


def run(times, inputs):
    g, _one, _common, L, R, M = lv.panel()
    K = {}
    E = {}
    for w, x in L.items():
        K[0, x] = branch(w)
        K[1, R[lv.swap(w)]] = 511 ^ branch(w)
        E[0, x] = branch(w, True)
        E[1, R[lv.swap(w)]] = 511 ^ branch(w, True)
    stats = []
    for width, code, target in [
        (9, K, 12066),
        (9, E, 12074),
        (10, {x: ten(w) for w, x in M.items()}, 11959),
        (11, {x: eleven(w) for w, x in M.items()}, 11905),
    ]:
        h = lv.replay(g, width == 9, code, width)
        assert h["total"] == target
        h["addresses"] = len(h.pop("table"))
        stats.append(h)
    return {"lower": prices(), "paths": physical(g, L, R), "witnesses": stats}
