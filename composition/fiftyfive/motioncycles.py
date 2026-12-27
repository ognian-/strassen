"""Exact conditional information under legal complete directed trails with loops."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import groupby, pairwise, permutations, product
from math import comb, fsum, lcm, log2
from time import perf_counter

from sympy import Matrix

from ..fiftyfour import _signed as signed
from ..fiftyfour._files import source
from ..fiftyfour.motionproof import calibration
from ..fiftyfour.signedorder import graph, verify
from ..fortyseven.common import past
from ..liv_pilot.frames import START, VALUES, G, L, change


def forecast(a, b, mode):
    return change(mode, (a, 0) if a else START, b)[1]


def key(x):
    return x[0], x[-1], tuple(sorted(Counter(pairwise(x)).items()))


def actual(x, mode):
    state = START
    cells = defaultdict(Counter)
    for h, v in enumerate(x):
        if h >= 2 and x[h - 1] == x[h - 2]:
            cells[x[h - 1]][state[1], v] += 1
        state = change(mode, state, v)
    score = Counter()
    for c in cells.values():
        score[c.total()] += 1
        score.update(c.values())
        for j in (0, 1):
            margins = Counter()
            for pair, r in c.items():
                margins[pair[j]] += r
            score.subtract(margins.values())
    return dict(score)


def bits(c):
    return fsum(float(v) * j * log2(j) for j, v in c.items() if j > 1)


def hyper(n, r, u):
    den = comb(n, u)
    assert den and 0 <= r <= n
    return den, {
        j: comb(r, j) * comb(n - r, u - j)
        for j in range(max(0, u + r - n), min(r, u) + 1)
    }


def cycle(d, r, u, h):
    """Integer weights with total denominator. h can be a rational expected overlap."""
    if r == d or u == d or min(r, u) == 0:
        return 1, {min(r, u): 1}
    t = Fraction(h, u)
    a, b = t.numerator, t.denominator
    assert 0 <= a <= b
    den, W = hyper(d - 1, r, u)
    _, X = hyper(d - 1, r - 1, u)
    return b * den, {
        j: (b - a) * W.get(j, 0) + a * X.get(j, 0) for j in sorted(W.keys() | X.keys())
    }


def composition(d, n):
    if d == 0:
        return int(n == 0)
    return comb(d + n - 1, n)


def vertex(d, n, left, right, special, h):
    """Counts of phi(j)=j*log2(j) in the expected empirical information at one vertex."""
    if not n or len(left) <= 1:
        return {}
    N = composition(d, n)
    out = Counter()

    @cache
    def positives(v):
        return {
            j: comb(v, j) * comb(d + n - 1 - v, n - j)
            for j in range(max(0, v + 1 - d), min(v, n) + 1)
        }

    # Total and outcome margins. A repeat at the final run has no following symbol.
    loss = composition(d, n - 1) if special else 0
    out[n] += N - loss
    out[n - 1] += loss
    for j, c in positives(d).items():
        out[n - j] -= c
    for v, u in right.items():
        if v:
            for j, c in positives(u).items():
                out[j] -= c
    for q, r in left.items():
        # Joint with the repeated outcome itself and the forecast margin.
        for t in range(n + 1):
            outside = composition(d - r, n - t)
            out[t] -= composition(r, t) * outside
            for j in range(min(t, r) + 1):
                out[t - j] += comb(r, j) * composition(j, t - j) * outside
        if special:
            # Pr(final is q); if nonempty remove one forced counter on its visit.
            p = r - Fraction(h[q, 0])
            p /= d - 1
            for t in range(n):
                y = p * composition(r, t) * composition(d - r, n - 1 - t)
                out[t] -= y
                out[t + 1] += y
        for v, u in right.items():
            if not v:
                continue
            R, Z = cycle(d, r, u, h[q, v])
            a = Counter()
            for t, y in Z.items():
                for j, c in positives(t).items():
                    a[j] += c * y
            assert a.total() == R * N
            for j, c in a.items():
                out[j] += Fraction(c, R)
    return {j: Fraction(c, N) for j, c in out.items() if j > 1 and c}


def split(x):
    runs = []
    loops = Counter()
    for symbol, g in groupby(x):
        runs.append(symbol)
        loops[symbol] += len(list(g)) - 1
    vertices = sorted(set(runs))
    edges = Counter(pairwise([0, *runs, 0]))
    degree = Counter(runs)
    return vertices, edges, degree, loops


def legal(x, mode):
    vertices, edges, degrees, loops = split(x)
    M = Matrix(
        [[degrees[u] if u == v else -edges[u, v] for v in vertices] for u in vertices]
    )
    # Root at the sentinel. 1 + (e_b-e_c)^T M^{-1} (e_a-e_b) is the
    # marked-turn tree factor. Sentinel coordinates are identically zero.
    A = M.inv()

    def entry(a, b):
        return (
            Fraction(A[vertices.index(a), vertices.index(b)])
            if a and b
            else Fraction(0)
        )

    out = Counter()
    details = []
    for b in vertices:
        d = degrees[b]
        if d == 1:
            continue
        incoming = {a: v for (a, y), v in edges.items() if y == b}
        right = {c: v for (y, c), v in edges.items() if y == b}
        left = Counter()
        h = Counter()
        for a, w in incoming.items():
            q = forecast(a, b, mode)
            left[q] += w
            for c, n in right.items():
                # Expected common paths hit both the incoming and outgoing subsets.
                h[q, c] += (
                    w * n * (entry(b, b) + entry(c, a) - entry(b, a) - entry(c, b))
                )
        assert all(sum(h[q, c] for c in right) == r for q, r in left.items())
        assert all(sum(h[q, c] for q in left) == u for c, u in right.items())
        block = vertex(d, loops[b], left, right, b == x[-1], h)
        out.update(block)
        details.append([b, d, loops[b], len(left), round(bits(block) * 1e6)])
    return dict(out), details


def histogram(c):
    if not c:
        return [1, []]
    d = lcm(*(x.denominator for x in c.values()))
    return d, [int(c.get(j, 0) * d) for j in range(2, max(c) + 1)]


def short():
    examples = []
    for d in range(1, 7):
        total = 0
        trails = []
        for t in permutations(range(1, d)):
            a = [0, *t, 0]
            m = dict(pairwise(a))
            trails.append([m[i] for i in range(d)])
        for r in range(d + 1):
            for u in range(d + 1):
                for h in range(max(r + u - d, 0), min(r, u) + 1):
                    target = set(range(h)) | set(range(r, r + u - h))
                    freqs = Counter(sum(j in target for j in p[:r]) for p in trails)
                    den, weights = cycle(d, r, u, h)
                    assert all(
                        weights.get(k, 0) * len(trails) == freqs[k] * den
                        for k in range(d + 1)
                    )
                    total += 1
        examples.append(total)
    return examples


def tiny():
    counts = []
    first = {}
    for n in range(1, 8):
        rows = defaultdict(list)
        for word in product((1, 2, 3), repeat=n):
            rows[key(word)].append(word)
        missing = 0
        for modes in (L, G):
            for words in rows.values():
                hand = Counter()
                for w in words:
                    hand.update(actual(w, modes))
                expected, _ = legal(words[0], modes)
                assert all(
                    expected.get(i, 0) * len(words) == hand[i] for i in range(2, n + 1)
                )
                if len(words) > 1:
                    observed = [bits(actual(w, modes)) for w in words]
                    if max(observed) > min(observed) + 1e-8:
                        missing += 1
                        if modes not in first:
                            first[modes] = [
                                words[observed.index(min(observed))],
                                words[observed.index(max(observed))],
                                round(bits(expected) * 1e6),
                            ]
        counts.append([len(rows), missing])
    return {"sets": short(), "classes": counts, "first": first}


def splice(x, mode):
    """Transposition of two consecutive nonempty excursions at one named cut."""
    cuts = defaultdict(list)
    for i, t in enumerate(x):
        cuts[t].append(i)
    anchors = []
    for b, U in cuts.items():
        for i, j, k in zip(U, U[1:], U[2:]):
            # Only a moved repeat can change the conditional statistic.
            if j - i == 1 or k - j == 1:
                anchors.append((i, j, k, b))
    for i, j, k, b in sorted(anchors):
        if j == i + 1 and k == j + 1:
            continue
        y = x[:i] + x[j:k] + x[i:j] + x[k:]
        assert key(x) == key(y)
        diff = bits(actual(y, mode)) - bits(actual(x, mode))
        if abs(diff) > 1e-8:
            return [b, i, j, k, round(diff * 1e6)]
    return None


def exchange_cases():
    """Replay the actual signed competitions at the physical readiness cuts."""
    previous = past(54, "signedorder")["words"]
    stock = past(54, "stock")
    circuits = json.loads(signed.FILE.read_text())
    X = signed.source()
    output = []
    for name in ("508", "509", "539", "565"):
        word = int(name)
        W = signed.insert(X[word], circuits["circuits"][name], circuits["pairs"])[0]
        p = signed.from_inputs(stock["inputs"], word)
        slots = signed.history(*p, W)["slots"]
        for g in previous[name]["groups"]:
            if not g.get("flips"):
                continue
            i = g["start"]
            U = W[i : i + g["length"]]
            t = slots[i]
            _, D = graph(U, t, p[2], not i)
            P = g["common"]
            locks = [
                (sum(1 << j for j in P[:off]), group) for off, group, _ in g["flips"]
            ]
            routes = verify(D, locks, P, U, p[2], t)
            for off, group, options in routes:
                signatures = []
                for order, hits in options:
                    debt = [0]
                    for j in order:
                        pos = group.index(j)
                        bit = 1 << (pos // 2)
                        assert U[j][1] == 2 - pos % 2 and bool(debt[-1] & bit) == bool(
                            pos % 2
                        )
                        debt.append(debt[-1] ^ bit)
                    assert debt[-1] == 0 and hits == ([2] if 3 in debt else [])
                    signatures.append(key(debt))
                assert signatures[0] == signatures[-1]
                assert all(x != signatures[0] for x in signatures[1:-1])
                output.append([word, t[0], off, group])
    assert len(output) == 10
    return output


def run(times, inputs):
    result = tiny()
    result["signed_exchanges"] = exchange_cases()
    rows = {}
    seen = {}
    for t in (2, 3):
        stamp = perf_counter()
        for g in (10, 11):
            for variant in ("original", "shuffle", "euler"):
                data = source(t, g, variant)
                x = tuple(VALUES.index(b) + 1 for b in data)
                item = rows[f"{t}.{g}.{variant}"] = {}
                for name, mode in [("line", L), ("square", G)]:
                    _, obs, old = calibration(data, name)
                    assert obs == round(1e6 * bits(actual(x, mode)))
                    label = key(x), mode
                    if label not in seen:
                        c, details = legal(x, mode)
                        q = round(bits(c) * 1e6)
                        # Canonical rational weight vector before applying log base 2.
                        packed = histogram(c)
                        digest = sha256(repr(packed).encode()).hexdigest()
                        seen[label] = (q, details, digest)
                    q, details, digest = seen[label]
                    item[name] = {
                        "microbits": [obs, old, q, obs - q],
                        "cells": details,
                        "weight_digest": digest,
                        "splice": splice(x, mode),
                    }
        times[str(t)] = perf_counter() - stamp
    result["named"] = rows
    return result
