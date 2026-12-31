"""Short physical lifts of the reversal example and fixed-colour checks."""

from collections import Counter
from itertools import product
from math import gcd

from ._edge import A, B, I, adj, alphabet, determinant, smith, times, tr, word

SITE = "++-+-+--"
SIGNS = {"a": A, "b": B, "A": adj(A), "B": adj(B)}


def matrix(w):
    return word(SIGNS[c] for c in w)


def expand(w, x, y):
    return "".join(x if c == "+" else y for c in w)


def colors(w, p):
    def act(c, k):
        x, y, z = c
        return {
            "a": (2 * x - y, x, z),
            "A": (y, 2 * y - x, z),
            "b": (x, 2 * y - z, y),
            "B": (x, z, 2 * z - y),
        }[k]

    def image(c):
        for k in w[::-1]:
            c = tuple(v % p for v in act(c, k))
        return c

    return sum(c == image(c) for c in product(range(p), repeat=3))


def search(positive):
    alphabet0 = "ab" if positive else "abAB"
    layers = [{"": I}]
    seen = {I}
    rows = []
    for d in range(2, 10):
        new = {}
        for w, M in layers[-1].items():
            for ch in alphabet0:
                N = times(M, SIGNS[ch])
                if N in seen:
                    continue
                seen.add(N)
                new[w + ch] = N
        layers.append(new)
        count = closed = 0
        hits = []
        for i in range(1, d):
            for x, X in layers[i].items():
                for y, Y in layers[d - i].items():
                    count += 1
                    P, Q = [
                        word(X if c == "+" else Y for c in z)
                        for z in [SITE, SITE[::-1]]
                    ]
                    assert tr(P) == tr(Q)
                    if tr(P) % 2:
                        closed += 1
                        if smith(P) != smith(Q):
                            hits.append([x, y, smith(P), smith(Q)])
        rows.append([d, count, closed, len(hits)])
        if hits:
            return rows, hits[0], Counter((t[2][1] * t[2][0]) for t in hits)
    raise AssertionError("no lift found")


def check(x, y, p=7):
    traces = []
    reports = []
    for w in [SITE, SITE[::-1]]:
        braid = expand(w, x, y)
        P = matrix(braid)
        assert tr(P) % 2
        fixed = colors(braid, p)
        assert fixed == p * gcd(smith(P)[0], p) * gcd(smith(P)[1], p)
        observed = []
        for suffix in ["", "a", "b", "A", "B", "aa", "bb", "AA", "BB"]:
            N = times(P, matrix(suffix))
            observed.append([suffix, bool(tr(N) % 2), abs(2 - tr(N))])
        reports.append(
            {
                "word": braid,
                "matrix": P,
                "smith": smith(P),
                "colours": fixed,
                "suffixes": observed,
            }
        )
        traces.append(abs(2 - tr(P)))
    assert traces[0] == traces[1] and reports[0]["colours"] != reports[1]["colours"]
    return reports


def joint(L, n):
    H = alphabet(L)
    counts = Counter()
    examples = {}
    for s in product((1, -1), repeat=n):
        if not all(s >= s[j:] + s[:j] for j in range(1, n)):
            continue
        P, Q = [word(H[c] for c in w) for w in (s, s[::-1])]
        assert tr(P) == tr(Q)
        a, b = smith(P), smith(Q)

        def size(p, t):
            return sum(x % p == 0 for x in t)

        gaps = tuple(size(p, a) - size(p, b) for p in (5, 17))
        assert max(map(abs, gaps)) <= 1
        counts[s.count(1), gaps] += 1
        examples.setdefault(
            (s.count(1), gaps), ["".join("+" if x == 1 else "-" for x in s), a, b]
        )
    return [
        [h, [[r, m, examples[j, r]] for (j, r), m in sorted(counts.items()) if h == j]]
        for h in range(n + 1)
    ]


def run(times=None, inputs=None):
    records = []
    for positive in (False, True):
        rows, (x, y, _P, _Q), det = search(positive)
        assert determinant(matrix(x)) == determinant(matrix(y)) == 1
        records.append(
            {
                "positive": positive,
                "rows": rows,
                "sample": [x, y],
                "determinants": sorted(det.items()),
                "check": check(x, y),
            }
        )
    return {
        "site": SITE,
        "costs": records,
        "joint": [joint((1, -7, 1, -6), n) for n in (8, 16)],
    }
