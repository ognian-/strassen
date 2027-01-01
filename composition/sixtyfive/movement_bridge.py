"""Both timing laws at renewal. Backwards occupancy links before the double."""

from itertools import pairwise, product

import numpy as np

from ..sixtyfour import movement_dates as old
from ._write import emit

r = old.r


def trace():
    sources, rosters = r.sources()
    ledger = old.route()
    records = []
    for i, roster in enumerate(rosters):
        service = r.Routes(sources, roster)
        p, _, u = r.supplies(service)
        chain = [*r.CUTS]
        start = set.union(*p[79:81])
        nodes = p + u
        target = p[2] | p[36]
        H, G, B, F = chain[5:1:-1]
        assert all(nodes.count(w) == 1 for w in (H, G, B, F))
        proof = []
        for q, a, b in ((H, 157, 0), (G, 0, 211), (B, 211, 78), (F, 78, 147)):
            C = r.closure(nodes, start, [q])
            assert a in C and b not in C and not C & target
            proof.append([sorted(q), sorted(C & q), len(C)])
        early = 0
        for path, edited, _, prices, picks in r.read("firstvacancy")[i]["rows"]:
            assert [v for v in path if v in {0, 211, 157, 78, 147}] == [
                147,
                78,
                211,
                0,
                157,
            ]
            assert {31, 32, 74, 75} <= set(edited)
            for x in [G, *r.FORK, {157}, {211}]:
                hits = set(picks[-1]) & x
                assert not hits or hits == {191} and path[-1] == 214
            assert all(not x & {211, 157} for x in [p[19], {62, 114, 208}])
            early += 1
        costs = []
        for n in (1, 2):
            for d in product(range(n), repeat=5):
                if any(x < y for x, y in pairwise(d)):
                    continue
                due = int(d[0] == d[2]) + int(d[2] == d[4])
                assert due >= 3 - n
                costs.append([n, list(d), due])
        records.append([proof, ledger[i][0], early, costs])
    return records


def pricing():
    V = r.prices()
    J = [r.joined(mode) for mode in ("flip", "move")]
    assert np.array_equal(J[0] & J[1], r.joined("fixed"))

    def push(B, t, f):
        return np.minimum(B, B[:, t:].min(1)[:, None] + f)

    def take(L, B):
        x, y = np.nonzero(L)
        T = np.zeros_like(B)
        np.maximum.at(T, x, B[y])
        return T

    out = []
    for f in (0, 1, 7, 11):
        ends = {
            d: [take(L, push(V[:, d:].max(1), d, f)) for L in J] for d in range(2, 15)
        }
        for a in range(1, 14):
            before = V[:, :a].max(1)
            law = [
                np.maximum.reduce(
                    [np.maximum(V[:, a:b].max(1), ends[b][j]) for b in range(a + 1, 15)]
                )
                for j in (0, 1)
            ]
            H = [push(P, a, f) for P in law]
            told = np.maximum.reduce([before, *[take(L, P) for L, P in zip(J, H)]])
            late = np.maximum(told, push(np.maximum.reduce(law), a, f))
            fixed = np.maximum(
                before, take(J[0] | J[1], push(np.maximum.reduce(law), a, f))
            )
            reuse = push(np.maximum.reduce(law), a, f) - np.maximum.reduce(H)
            x, y = map(int, np.unravel_index(reuse.argmax(), reuse.shape))
            direct = [
                int((reuse > 0).sum()),
                int(reuse.max()),
                [x, y, *[v[x].tolist() for v in law]] if reuse[x, y] > 0 else None,
            ]
            diff = late - told
            strict = np.argwhere(diff > 0)
            cases = []
            for x, y in strict[:1]:
                cases.append([int(x), int(y), *[v[x].tolist() for v in law]])
            assert (late <= fixed).all()
            out.append(
                [
                    f,
                    a,
                    *[old.message(M) for M in (told, late, fixed)],
                    len(strict),
                    int(diff.max()),
                    cases,
                    direct,
                    int((fixed > late).sum()),
                ]
            )
    return out


def run():
    return {"trace": trace(), "choices": pricing()}


if __name__ == "__main__":
    emit(run)
