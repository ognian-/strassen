"""Refit the 37 public leaves with all options on each selected private kit."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from ..fiftyeight.calibrations_spares import H, O, U, extend, masks
from ..fiftyfour._reserve import P
from ..fiftysix.sparebits import allowed
from ..fortyseven.common import past

PAIRS = (*combinations(O, 2), H)
WANTS = tuple(tuple(sorted((i, h))) for i in O for h in H)
NEED = (1 << len(WANTS)) - 1


def names(n):
    return [i for i in range(n.bit_length()) if n >> i & 1]


def solve(must, offers):
    @cache
    def fill(t, used):
        req = must & ~used
        if not t:
            return () if not req else None
        if req.bit_count() > t.bit_count():
            return None
        by = {i: [] for i in names(t)}
        for j in names(req):
            by[-1 - j] = []
        for j, k, h in offers:
            if used >> j & 1 or not k & t:
                continue
            entries = [(j, k & t, h)]
            if (k & t).bit_count() == 2:
                entries.extend((j, 1 << i, h) for i in names(k & t))
            if req >> j & 1:
                by[-1 - j].extend(entries)
            for x in entries:
                for i in names(x[1]):
                    by[i].append(x)
        for j, c, h in min(by.values(), key=len):
            rec = fill(t ^ c, used | 1 << j)
            if rec is not None:
                return ((j, c, h), *rec)
        return None

    ans = fill(NEED, 0)
    fill.cache_clear()
    return ans


def signature(labels):
    money, single, wild = masks(labels)
    pots = [i for i, p in enumerate(P) if p <= 3377 and money >> i & 1]
    assert len(pots) == 21
    affordable = sum(1 << j for j in pots)
    assert single[H] & affordable == 1 << 31

    def ext(T):
        return extend(tuple(labels[j] for j in U if j not in T)) & affordable

    assert all(not ext(t) for t in combinations(O, 4))
    actions = []
    for p in PAIRS:
        cand = []
        for j in O if p == H else H:
            t = tuple(sorted((*p, j)))
            if not allowed(t):
                continue
            h = sum(1 << q for q, w in enumerate(WANTS) if set(w) <= set(t))
            assert h.bit_count() == 2
            cand.append((t, h, wild[t] & affordable))
            if p == H:
                assert wild[t] & affordable == 1 << 31
            else:
                for u in O:
                    if u not in p:
                        assert (ext((*t, u)) & single[p]) == single[p] & affordable
        assert len({c[2] for c in cand}) == 1
        actions.append(tuple(cand))
    return pots, single, actions


def proposals(K, single, actions, r):
    def size(m):
        return ((m & K).bit_count() + r - 1) // r

    alone = [1 + 7 * size(single[p]) for p in PAIRS[:-1]] + [9]
    grouped = [1 + 8 * size(v[0][2]) if v[0][2] & K else 100 for v in actions]
    return tuple(alone), tuple(grouped)


def optimize(labels):
    pots, single, actions = signature(labels)
    kits = [
        K
        for v in combinations(pots, 5)
        for K in [sum(1 << j for j in v)]
        if all(K & m for m in single.values())
    ]
    assert all(31 in names(K) for K in kits)

    @cache
    def check(must, may):
        return solve(
            must,
            tuple(
                (i, k, l)
                for i, A in enumerate(actions)
                if may >> i & 1
                for l, (t, k, _) in enumerate(A)
            ),
        )

    def trial(K, r):
        a, b = proposals(K, single, actions, r)
        floor = max(9, max(map(min, a, b)))
        for x in sorted({9, *a, *b}):
            if x < floor or x >= 100:
                continue
            must = sum(1 << i for i, v in enumerate(a) if v > x)
            may = sum(1 << i for i, v in enumerate(b) if v <= x)
            path = check(must, may)
            if path is not None:
                return x, path
        return 100, None

    def receipt(K, path):
        W = {j: (c, l) for j, c, l in path}
        rows = []
        for i, p in enumerate(PAIRS):
            c, l = W.get(i, (0, 0))
            t, m, R = actions[i][l]
            assert m & c == c and set(p) <= set(t)
            rights = names(K & (R if c else single[p]))
            assert rights
            for y in rights:
                for j in U:
                    if j in t:
                        continue
                    if p != H and not c and j in H:
                        continue
                    ell = [labels[x] for x in U if x not in (*t, j)] + [y]
                    assert extend(tuple(ell[:-1])) >> y & 1
            rows.append([t, [p, *[WANTS[j] for j in names(c)]], rights])
        assert sorted(u for _, W, _ in rows for u in W) == list(combinations(U, 2))
        return rows

    hist = Counter()
    winners = {}
    for K in kits:
        best = tuple(trial(K, r) for r in range(1, 6))
        prices = tuple(x for x, _ in best)
        hist[prices] += 1
        for r, (x, path) in enumerate(best, 1):
            if x < winners.get(r, (101,))[0]:
                winners[r] = (x, K, path)
    details = [
        [r, x, names(K), receipt(K, path)] for r, (x, K, path) in winners.items()
    ]
    checks = check.cache_info().currsize
    check.cache_clear()
    return {
        "start": labels,
        "kits": len(kits),
        "hist": [[*h, n] for h, n in sorted(hist.items())],
        "tests": checks,
        "winners": details,
    }


def run():
    old = past(56, "sparebits")
    previous = past(58, "calibrations_spares")
    hist = past(59, "cohort")["spares"]
    assert old["label tree"][:2] == [9, 45]
    out = []
    for (labels, base), install, control in zip(
        old["banks"], previous, hist, strict=True
    ):
        assert len(base) == 165 and sum(P[i] for i in labels) == 36995
        key = install["leaves"][10][1]
        assert [4, 7] in key and len(control["rows"][10][0]) == 3
        assert install["lower"] == [3377, [7, 9]]
        out.append(optimize(labels))
    extend.cache_clear()
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
