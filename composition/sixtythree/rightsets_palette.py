"""The same two-address promise on every bin, and hardware across appointments."""

import functools
import operator
from collections import Counter
from itertools import combinations

from ..sixtytwo.rightsets_bins import bins, m
from ._write import emit


def catalogue(M):
    old = m.read("rightsets_marks", 60)["examples"]
    prior = m.read("rightsets_marks", 61)
    extra = [s for s, _ in prior["all_named"]]
    data = m.read("rightsets_bins", 62)
    success = {i: (b, Y) for i, b, Y in data["feasible"]}
    lookup = {i: (b, T) for i, b, T in data["policies"]}
    jobs = {}
    info = []
    for s, target in [(m.reshape(v), v["arrival"]) for v in old] + [
        (s, M.V) for s in extra
    ]:
        Z, K, V, W = s
        for a in m.addresses(s):
            key = (1, a, sum(V), 969, *m.chunks(target), *Z, *K, *V, *W)
            q = jobs.setdefault(key, len(jobs))
            i = len(info)
            b, Y = data["controls"][i][1:] if i < 11 else success.get(i, (999, []))
            tokens = None
            if b < 999:
                val, tokens = lookup[q]
                assert val == b
                cost, seen, _reg = bins(M, s, target, a, tokens)
                assert [cost, seen] == [b, Y]
                assert len({c for _, c in Y if c}) <= 2
            info.append((s, target, a, b, Y, tokens))
    return info, prior


def fragments(M, tokens):
    def end(t, g):
        q = tokens[t]
        if q == -2:
            return end(end(t + 1, g), g)
        if not q:
            return t + 1
        t += 2
        for a in M.fork(g, q):
            t = end(t, a)
        return t

    cuts = []
    t = 2
    for g in M.fork(M.top, tokens[0]):
        n = end(t, g)
        cuts.append(tokens[t:n])
        t = n
    assert t == len(tokens)
    return cuts


def run():
    M = m.Game()
    info, prior = catalogue(M)
    spare = fragments(M, info[1][-1])[-1]
    controls = []
    records = []
    cross = []
    for i, (s, t, a, b, Y, V) in enumerate(info):
        if i < 11:
            controls.append([a, b, Y])
            continue
        if b == 999:
            continue
        one = prior["runs"][prior["all_named"][i - 11][1][0]]["edits"] or 999
        assert one >= b
        A = [d for _, d in Y if d]
        records.append([i, s[0][0], s[0][-1], s[3][1], sum(s[2]), b, one, A])
        if 264 in A:
            R = fragments(M, V)
            U = V[:2] + functools.reduce(operator.iadd, R[:-1], []) + spare
            try:
                price, Q, _reg = bins(M, s, t, a, U)
                cross.append([i, price - b, Q])
            except AssertionError:
                cross.append([i, None, None])
    assert len(records) == 72
    profile = Counter((k, f, bool(w), v, p, c) for i, k, f, w, v, p, c, u in records)
    menus = []
    for n in range(1, 6):
        for P in combinations([6, 40, 128, 264, 768], n):
            offered = [i for i, *_, a in records if set(a) <= set(P)]
            outside = [
                i
                for i, (a, b, Y) in enumerate(controls)
                if b < 999 and {x for _, x in Y if x} <= set(P)
            ]
            menus.append([P, len(offered), outside])
    assert controls[4][1] == m.read("appointment", 62)["minimum"] == 13
    return {
        "controls": controls,
        "rows": records,
        "counts": sorted(profile.items()),
        "hardware": menus,
        "cross": cross,
    }


if __name__ == "__main__":
    emit(run)
