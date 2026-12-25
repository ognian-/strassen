"""Exact volumes with two leading terms at price one for the quadratic Jones lifts."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement
from math import comb

import numpy as np

from ..fiftythree.degree import READINGS, START, cones, rows


def facets():
    labels, V = rows(2)
    init = list(cones(V, START[2]))
    v = np.array(V.tolist(), np.int64)
    b, w, t = zip(*init, strict=True)
    b = np.array(b)
    w = np.array(w)
    t = np.array(t)
    inv = np.array(
        [
            (int(weight) * V[list(face), :].inv()).tolist()
            for face, weight in zip(b, w, strict=True)
        ],
        np.int64,
    )
    return layout("".join(labels), v, b, w, t, inv)


def layout(labels, v, b, w, t, inv):
    n = len(labels)
    assert np.array_equal(inv.sum(axis=2), t)
    assert (inv @ v[b] == w[:, None, None] * np.eye(n, dtype=np.int64)).all()
    # Adjacencies of facets visible from the origin's opposite side.
    out = {}
    for i, face in enumerate(b):
        faceset = frozenset(face)
        for j in range(n):
            key = faceset - {face[j]}
            out.setdefault(key, []).append((i, j))
    neighbor = np.full((len(w), n), len(w))
    for k, z in out.items():
        if len(z) == 2:
            (i, j), (h, q) = z
            neighbor[i, j] = h
            neighbor[h, q] = i
        else:
            assert len(z) == 1
            assert np.any(v[list(k)].sum(axis=0) == 0)
    return labels, v, w, t, inv, neighbor, b


def possible(labels, w, t, cap):
    n = len(labels)
    limit = 2 ** (n + 9)
    low = np.minimum.accumulate(t[:, ::-1], axis=1)[:, ::-1]
    result = {}

    def visit(prefix, first, r, dots):
        if not r:
            result[prefix] = int(np.maximum(w, dots).sum())
            return
        for j in range(first, n):
            v = dots + 2 * t[:, j]
            if np.maximum(w, v + 2 * (r - 1) * low[:, j]).sum() <= limit:
                visit(prefix + labels[j], j, r - 1, v)

    for k in range(2, cap + 1):
        visit("", 0, k, 0)
    return result


def insert(x, w, t, inv, neighbor):
    """Placing triangulation. Only the newly exposed boundary is needed."""
    delta = x @ t.T - w
    visible = np.r_[delta > 0, False]
    i, j = np.where(visible[:-1, None] & ~visible[neighbor])
    dual = inv[i, :, j]
    wt = dual @ x
    assert (wt >= 0).all()
    normals = wt[:, None] * t[i] - delta[i, None] * dual
    assert not (normals % w[i, None]).any()
    keep = wt > 0
    return np.r_[w[delta <= 0], wt[keep]], np.vstack(
        (t[delta <= 0], (normals // w[i, None])[keep])
    )


def vectors(labels, words):
    return np.asarray([[s.count(i) for i in labels] for s in words], np.int64)


def all_volumes(box, points, single):
    _, v, w, t, inv, neighbor, _ = box
    vols = np.zeros((len(points),) * 2, np.int64)
    for i, x in enumerate(points):
        b, g = insert(x, w, t, inv, neighbor)
        assert np.all(v @ g.T <= b) and np.all(x @ g.T <= b)
        assert b.sum() == single[i]
        vols[i] = np.maximum(b, points @ g.T).sum(axis=1)
    assert (vols == vols.T).all()
    return vols


class Filtration:
    def __init__(self, name):
        self.name = name
        self.order = cache(self.order)
        self.halves = cache(self.halves)
        self.key = {"u": "udynptsblera", "y": "yudnptsblera", "pst": "ptsudynblera"}[
            name
        ]

    def verify(self):
        # The same leaders work after freely subtracting inputs of degree <=2.
        import sympy as sp

        from .. import jones_degree as jd

        for i, lead in READINGS.items():
            f = sp.Poly(jd.ORIGINAL[i - 1], *jd.INPUTS)
            terms = [
                "".join(str(s) * k for s, k in zip(jd.INPUTS, w, strict=True))
                for w in f.monoms()
                if sum(w) > 2
                and all(
                    str(s) in self.key or not k
                    for s, k in zip(jd.INPUTS, w, strict=True)
                )
            ]
            assert max(terms, key=self.order) == lead

    def order(self, word):
        k = len(word) if self.name != "pst" else toll(word)
        for i in self.key:
            k = k * 32 + word.count(i)
        return k

    def halves(self, word):
        parts = {((), ())}
        for c in word:
            parts = {(p + (c,), q) for p, q in parts} | {
                (p, q + (c,)) for p, q in parts
            }
        return sorted(
            {
                tuple(sorted((self.order("".join(i)), self.order("".join(j)))))
                for i, j in parts
                if i and j
            }
        )

    def supply(self, pool):
        inds = sorted(map(self.order, pool))
        terms = Counter(i + j for i, j in combinations_with_replacement(inds, 2))
        top = max((k for k, t in terms.items() if t > 1), default=0)
        return inds, terms, top

    def possible_product(self, triple, word):
        inds, terms, top = triple
        b = self.order(word)
        if b in terms:
            return True
        if b > top:
            return False
        for i, j in self.halves(word):
            s = bisect_left(inds, i)
            t = bisect_left(inds, j)
            if t < len(inds) and inds[s] + inds[t] <= top:
                return True
        return False

    def support(self, pool, goals):
        table = self.supply(pool)
        return all(self.possible_product(table, w) for w in goals)

    def doable(self, names, axes):
        @cache
        def before(S):
            if not S:
                return ()
            for v in S:
                T = tuple(x for x in S if x != v)
                if self.flagged(T, axes, (v,)) and self.support([*T, *axes], [v]):
                    prior = before(T)
                    if prior is not None:
                        return (*prior, v)
            return None

        return before(tuple(sorted(names)))

    def flagged(self, names, axes, flags=None):
        if flags is None:
            flags = READINGS.values()
        triples = self.supply([*axes, *names])
        terms = triples[1]
        need = set(names) | set(flags)
        falls = sorted(
            (self.order(x) for x in need if self.order(x) not in terms), reverse=True
        )
        spare = sorted(
            (x for x, n in terms.items() for _ in range(n - 1)), reverse=True
        )
        return len(falls) <= len(spare) and all(
            f < s for f, s in zip(falls, spare, strict=False)
        )

    def reach(self, names, axes):
        ready = set(axes)
        unseen = set(names)
        while unseen:
            terms = self.supply(ready)
            more = {x for x in unseen if self.possible_product(terms, x)}
            if not more:
                break
            ready.update(more)
            unseen -= more
        return ready


def place(box, x):
    labels, v, w, t, inv, neighbor, b = box
    delta = x @ t.T - w
    if max(delta) <= 0:
        return box
    visible = np.r_[delta > 0, False]
    i, j = np.where(visible[:-1, None] & ~visible[neighbor])
    dual = inv[i, :, j]
    wt = dual @ x
    assert (wt >= 0).all()
    keep = wt > 0
    i, j, h, wt = i[keep], j[keep], dual[keep], wt[keep]
    faces = b[i].copy()
    faces[np.arange(len(i)), j] = len(v)
    # Exact inverse update for a single replaced row.
    diff = x @ inv[i]
    diff[np.arange(len(i)), j] -= w[i]
    duals = wt[:, None, None] * inv[i] - h[:, :, None] * diff[:, None, :]
    assert not (duals % w[i, None, None]).any()
    inv1 = np.concatenate((inv[delta <= 0], duals // w[i, None, None]))
    b1 = np.concatenate((b[delta <= 0], faces))
    w1 = np.r_[w[delta <= 0], wt]
    return layout(labels, np.vstack([v, x]), b1, w1, inv1.sum(axis=2), inv1)


def cliques(box, words, P, i, ids, checker, data, prefix=(), exhaust=False):
    data["nodes"] += 1
    # Test if every branch of r promising pivots can have nine members.
    x = P[i]
    box = place(box, x)
    labels, _, w, t, *_ = box
    assert w.sum() <= 2**21
    here = (*prefix, i)
    if len(here) == 9:
        data["leaves"] += 1
        loc = [words[j] for j in here]
        if (
            set(loc) <= checker.reach(loc, labels)
            and checker.flagged(loc, labels)
            and checker.support([*loc, *labels], READINGS.values())
        ):
            data["orders_tested"] += 1
            prior = checker.doable(loc, labels)
            if prior:
                return [list(prior)]
        return []
    good = np.maximum(P[ids] @ t.T, w).sum(axis=1) <= 2**21
    choices = [v for j, v in enumerate(ids) if good[j]]
    if len(here) + len(choices) < 9:
        return []
    ok = checker.reach([words[j] for j in (*here, *choices)], labels)
    if any(words[j] not in ok for j in here):
        return []
    choices = [j for j in choices if words[j] in ok]
    if len(here) + len(choices) < 9:
        return []
    hits = []
    for pos, k in enumerate(choices):
        if len(choices) - pos + len(here) < 9:
            break
        y = cliques(box, words, P, k, choices[pos + 1 :], checker, data, here, exhaust)
        if y and not exhaust:
            return y
        hits.extend(y)
    return hits


def toll(word):
    return len(word) + 2 * sum(word.count(c) for c in "pst")


def certify(box, words, P, pass2):
    # The required projection on (p,s,t) exposes a two-dimensional cubic.
    trials = {}
    counts = pass2.sum(axis=1)
    assert all(
        not set(words[j]) & set("pst")
        for j in np.flatnonzero(pass2[words.index("dduuuuuuuy")])
    )
    for x, y, num in [
        ("aa", "rr", 4389),
        ("dy", "rr", 4263),
        ("duuy", "aduuuuuyyy", 3654),
        ("dduuuuuuuy", "aduuuy", 4074),
    ]:
        partial = place(box, P[words.index(x)])
        w, t = partial[2:4]
        assert int(np.maximum(w, P[words.index(y)] @ t.T).sum()) == 512 * num
    for name in ("u", "y", "pst"):
        checker = Filtration(name)
        checker.verify()
        stats = {}
        survivors = []
        for i, s in enumerate(words):
            if counts[i] < 8:
                continue
            if name == "u":
                if len(s) < 10:
                    continue
            elif name == "y":
                if len(s) != 10 or s.count("y") < 3:
                    continue
            else:
                if toll(s) < 10 or not set("pst") & set(s):
                    continue
                if toll(s) == 10 and not all(
                    pass2[i, words.index(t)] for t in ("du", "duu")
                ):
                    continue
            ids = list(np.flatnonzero(pass2[i] & (counts >= 8)))[::-1]
            data = Counter()
            found = cliques(
                box,
                words,
                P,
                i,
                ids,
                checker,
                data,
                exhaust=(name == "u" and s == "dduuuuuuuy"),
            )
            if found:
                survivors.append(s)
            stats[s] = {"others": len(ids), "tree": dict(data), "filters_allow": found}
        if name == "u":
            assert set(survivors) == {"dduuuuuuuy", "aduuuuuyyy"}
            cluster = stats["dduuuuuuuy"]["filters_allow"]
            common = set.intersection(*map(set, cluster))
            extra = set.union(*map(set, cluster)) - common
            assert len(cluster) == 10 and common == {
                "du",
                "duu",
                "duuu",
                "duuuy",
                "duuuuy",
                "dduuuuuuuy",
            }
            assert extra == {"ae", "al", "ay", "aee", "aryy"}
            # The only possible coefficient on the high gate of degree two
            # would need leader uy. There is only one possible 6+5 product.
            for hit in cluster:
                assert "uy" not in hit and sorted(map(len, hit))[-3:] == [5, 6, 10]
        else:
            assert not survivors
        trials[name] = stats
    return trials


def run(times, inputs):
    box = facets()
    labels, _, w, t, *_ = box
    den = 2 ** len(labels)
    cap = 24
    ok = possible(labels, w, t, cap)
    assert max(map(len, ok)) == cap // 2
    words = list(ok)
    deg = np.array(list(map(len, words)))
    P = 2 * vectors(labels, words)
    vols = all_volumes(box, P, list(ok.values()))
    pass2 = vols <= 512 * den
    assert pass2.diagonal().all()
    np.fill_diagonal(pass2, False)
    first, high = deg == 2, deg >= 6
    support = pass2.sum(axis=1)
    live = (pass2[:, first].any(axis=1) | first) & (pass2[:, high].any(axis=1) | high)
    changed = 1
    while changed:
        q = live & (pass2[:, live].sum(axis=1) >= 8)
        q &= np.all(
            np.array(
                [
                    ((pass2[:, live & (deg <= k)]).sum(axis=1) + (deg <= k) >= j)
                    for k, j in [(2, 1), (4, 2), (8, 3)]
                ]
            ),
            axis=0,
        )
        q &= pass2[:, live & high].any(axis=1) | high
        changed = int(q.sum() != live.sum())
        live = q
    trials = certify(box, words, P, pass2)
    sample = {}
    for name in [
        "aa",
        "al",
        "bn",
        "duuuuy",
        "dy",
        "ee",
        "pp",
        "rr",
        "ryy",
        "rryyyy",
        "uu",
        "yy",
        "yyyy",
        "aduuy",
    ]:
        if name not in ok:
            score = np.maximum(w, 2 * vectors(labels, [name]) @ t.T).sum()
            sample[name] = {"alone": str(Fraction(int(score), den))}
            continue
        i = words.index(name)
        j = pass2[i]
        sample[name] = {
            "alone": str(Fraction(int(ok[name]), den)),
            "other": int(j.sum()),
            "quadratic": int((j & first).sum()),
            "high": int((j & high).sum()),
            "survivors": int((j & live).sum()),
            "failed_quadratics": [
                p
                for p, f in zip(words[: first.sum()], j, strict=False)
                if not f and p != name
            ],
        }
    critical = []
    for i, s in enumerate(words):
        if not first[i]:
            break
        for j in range(i):
            if not pass2[i, j]:
                critical.append([words[j], s, str(Fraction(int(vols[i, j]), den))])
    return {
        "axes": labels,
        "flag_tests": trials,
        "degree_limit": cap,
        "projected": sum(comb(len(labels) + k - 1, k) for k in range(2, cap + 1)),
        "vertices": len(words),
        "pairs": comb(len(words), 2),
        "compatible": int(pass2.sum() // 2),
        "facets": len(w),
        "base": str(Fraction(int(w.sum()), den)),
        "survive": int(live.sum()),
        "first_with_high": int(pass2[first, :][:, high].sum()),
        "quadratic_failures": critical,
        "by_degree": [
            [
                i,
                int((deg == i).sum()),
                int(((deg == i) & live).sum()),
                int(support[deg == i].min()),
                int(support[deg == i].max()),
            ]
            for i in sorted(set(map(int, deg)))
        ],
        "samples": sample,
        "volume_matrix_sha256": sha256(vols.astype("<i8").tobytes()).hexdigest(),
    }
