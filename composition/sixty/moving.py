"""Six fluxes, five marked directions and a moving complex return map."""

import argparse
import json
from collections import Counter
from itertools import combinations, pairwise, product
from pathlib import Path

import numpy as np

from ..lvi_pilot import transport as T
from ..lvi_pilot import triples
from .frames import decomposition
from .pencil import modrank


def holonomy(word):
    sites = T.path(word)
    assert len(sites) == 34
    A = T.I
    B = T.I
    V = []
    for p, q in pairwise(sites):
        V.append((q[0] - p[0], q[1] - p[1]))
        step = T.edge(p, q)
        assert T.automorphism(step)
        A = T.compose(step, A)
        B = T.compose(T.compose(T.gauge(q), T.compose(step, T.inverse(T.gauge(p)))), B)
        assert B == T.compose(T.gauge(q), T.compose(A, T.inverse(T.gauge(sites[0]))))
    assert T.compose(A, A) == T.I
    assert max(x * x + y * y for x, y in V) == 1024
    power = [
        [
            sum(x * v + y * w for (x, y), (v, w) in zip(V, V[k:] + V[:k], strict=True)),
            sum(x * w - y * v for (x, y), (v, w) in zip(V, V[k:] + V[:k], strict=True)),
        ]
        for k in range(len(V))
    ]
    # Winding about points just above baseline in the cylinder chart measured
    # by the two upward cuts, one per A or B passage; seam fixed.
    assert [T.edge(p, q) for p, q in pairwise(sites) if T.edge(p, q) != T.I] == [
        T.A if s == "A" else T.B for s in word
    ]
    assert T.experiment(word, True)[1] == T.experiment(word, True, T.gauge)[1]
    return {
        "word": word,
        "power": power,
        "frame": A,
        "gauge": B,
        "seam": list(map(str, T.experiment(word, True)[1])),
    }


def images(X, zero=0):
    return [int(i != zero) for i in X[:5]]


def universe():
    states = [(*v, (-sum(v)) % 3) for v in product(range(3), repeat=5)]
    for rev in [False, True]:
        H = np.array(decomposition(rev)["residue"])
        assert {
            tuple(int(j) for j in w) for w in (np.array(states)[:, :5] @ H.T) % 3
        } == set(states)
    return states


def profile(states, values):
    pairs = list(combinations(range(6), 2))
    t = np.array(states)
    # Choose representatives with last character zero.
    C = t @ np.column_stack([t[:, :5], np.zeros(len(t), dtype=np.int64)]).T % 3
    mass = np.array(values, dtype=np.int64)
    table = np.array([mass @ (C == k) for k in range(3)]).T
    active = np.flatnonzero(np.ptp(table, axis=1))
    by = Counter()
    witness = {}
    cover = [0] * 15
    for c in active:
        w = (*states[c][:5], 0)
        counts = Counter(w)
        k = 6 - max(counts.values())
        by[k] += 1
        witness.setdefault(str(k), [w, list(map(int, table[c]))])
        for r, (a, b) in enumerate(pairs):
            if w[a] == w[b]:
                cover[r] |= 1 << int(c)
    # Union of frequency supports covered >= 1, 2, 3 times.
    whole = sum(1 << int(i) for i in active)
    best = [16] * 3
    count = [0] * 3
    opt = [None] * 3

    def visit(i, bits, once, twice, thrice):
        if i == 15:
            n = bits.bit_count()
            for j, m in enumerate((once, twice, thrice)):
                if m != whole or n > best[j]:
                    continue
                if n < best[j]:
                    best[j] = n
                    count[j] = 0
                    opt[j] = [pairs[u] for u in range(15) if (bits >> u) & 1]
                count[j] += 1
            return
        a = cover[i]
        visit(
            i + 1, bits | (1 << i), once | a, twice | (once & a), thrice | (twice & a)
        )
        visit(i + 1, bits, once, twice, thrice)

    visit(0, 0, 0, 0, 0)
    w = witness["4"][0]
    groups = [
        [x for x in states if sum(v * y for v, y in zip(w, x, strict=True)) % 3 == j]
        for j in range(3)
    ]
    for trip in combinations(range(6), 3):
        q = [Counter(tuple(x[j] for j in trip) for x in group) for group in groups]
        assert q[0] == q[1] == q[2]
    return {
        "by": dict(sorted(by.items())),
        "witness": witness,
        "prices": best,
        "ways": count,
        "omit": opt,
    }


def decisions(states):
    _, _, val = triples.lookup()
    ans = [int(val[tuple(images(x))] == triples.HIGH) for x in states]
    return ans


def tilt(states):
    gram, _, _ = triples.lookup()
    table = triples.rotated(gram)
    keys = table["disconnected_words"]
    return [
        int(sum(b * 2 ** (4 - i) for i, b in enumerate(images(x))) in keys)
        for x in states
    ]


def coordinates(h):
    # Evaluate a basis word in the complete-graph quotient.
    signs = [(0, 1, -1)[j] for j in h[:-1]]
    k = sum(int(i != 0) for i in signs)
    c = (-5) ** k
    if k >= 2:
        c += 3 * 25 * (-5) ** (k - 2) * sum(a * b for a, b in combinations(signs, 2))
    return [c % 9, *[(5 * a) % 3 for a in signs]]


def lines(states, pairs):
    out = []
    for i, j in pairs:
        blocks = {}
        for k, x in enumerate(states):
            blocks.setdefault(
                tuple(a for p, a in enumerate(x) if p not in (i, j)), []
            ).append(k)
        assert all(len(trip) == 3 for trip in blocks.values())
        out.extend(blocks.values())
    return out


def smith():
    from sympy import zeros
    from sympy.matrices.normalforms import smith_normal_form

    states = [(*t, (-sum(t)) % 3) for t in product(range(3), repeat=3)]
    answer = []
    for pairs in [[(0, 1), (1, 2), (1, 3), (2, 3)], list(combinations(range(4), 2))]:
        rows = lines(states, pairs)
        A = zeros(len(rows), len(states))
        for i, row in enumerate(rows):
            for j in row:
                A[i, j] = 1
        counts = Counter(abs(int(j)) for j in smith_normal_form(A).diagonal())
        answer.append(dict(sorted(counts.items())))
    return answer


def translate(states, values):
    t = np.array(states, dtype=np.int64)[:, :5]
    codes = ((t[:, None, :] + t[None, :, :]) % 3) @ np.array([81, 27, 9, 3, 1])
    return np.array(values, dtype=np.int64)[codes]


def info(states, values):
    t = translate(states, values)
    table = Counter(
        tuple(map(int, t[j, [0, 121, 242]])) for j, h in enumerate(states) if h[5] == 0
    )
    assert all(
        x == values[states.index(tuple((-a) % 3 for a in h))]
        for x, h in zip(values, states, strict=True)
    )
    return {
        **profile(states, values),
        "total": sum(values),
        "ternary_rank": modrank(t, 3),
        "shifts": [[k, v] for k, v in sorted(table.items())],
    }


def run():
    states = universe()
    first = decisions(states)
    other = tilt(states)
    diff = [a - b for a, b in zip(first, other, strict=True)]
    names = ["original", "tilted", "contrast"]
    Q = np.array([coordinates(x) for x in states], dtype=np.int64)
    mod = np.array([9, *([3] * 5)])
    readings = lines(states, list(combinations(range(6), 2)))
    assert not (Q[readings].sum(axis=1) % mod).any()
    profiles = {}
    for name, val in zip(names, [first, other, diff], strict=True):
        prof = info(states, val)
        prof["complete_residue"] = (val @ Q % mod).tolist()
        profiles[name] = prof
    flights = [holonomy(w) for w in T.WORDS[:2]]
    assert flights[0]["power"] == flights[1]["power"]
    assert T.I == flights[0]["frame"] != flights[1]["frame"]
    assert all(T.automorphism(g) for g in (T.A, T.B, T.C))
    return {
        "flights": flights,
        "escape": triples.dynamics(),
        "local_smith": smith(),
        "channels": profiles,
        "lost": lost(states, first, other),
    }


def lost(states, a, b):
    # A character missing from the contrast. Recheck all its translates.
    table = translate(states, np.array(a) - np.array(b))
    groups = [np.array([(x[1] + x[3]) % 3 == i for x in states]) for i in range(3)]
    masses = np.stack(groups) @ np.column_stack([a, b])
    assert np.array_equal(masses, [[43, 33], [44, 34], [44, 34]])
    assert not np.ptp(np.stack(groups) @ table, axis=0).any()
    return masses.tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    data = run()
    args.out.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
