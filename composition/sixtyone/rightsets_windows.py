"""One physical support out, or one parity backup from the actual catalogue."""

from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.rightsets import read
from ..sixty.rightsets_windows import PHYS as P
from ..sixty.rightsets_windows import TAB as T
from ..sixty.rightsets_windows import census, obligations
from .rightsets_common import emit


@cache
def clean(S, Q, n):
    if S.bit_count() <= 1:
        return S.bit_length() - 1
    if S.bit_count() > 1 << n:
        return None
    for j in sorted(Q, key=lambda j: abs((T[j] & S).bit_count() * 2 - S.bit_count())):
        R = tuple(k for k in Q if P[k] != P[j])
        x = T[j] & S
        y = S ^ x
        if not x or not y:
            continue
        a = clean(x, R, n - 1)
        if a is None:
            continue
        b = clean(y, R, n - 1)
        if b is not None:
            return [j, a, b]


def trace(i, Q, trees, x, missing=-1, damage=0):
    v = trees[1 - (T[i] >> x & 1)]
    W = [i]
    while isinstance(v, list):
        j = v[0]
        assert j in Q and P[j] not in {P[k] for k in W}
        a = 1 - (T[j] >> x & 1)
        if P[j] == missing:
            assert damage
            a = 1 - a if damage == 1 else 2
        W.append(j)
        v = v[a + 1]
    assert x == v
    return W


def persistent(i, d, fixed, Q, X, paths):
    n = 5 + int(fixed) + 2 * int(d == 3)
    hist = Counter()
    for x in range(16):
        for loss in [-1, *sorted({P[k] for k in Q})]:
            for hit in [0] if loss == -1 else ([-1, 1] if d == 3 else [-1]):
                W = trace(i, Q, X, x, loss, hit)
                assert len(W) <= n
                if loss == -1:
                    assert [x, 0, 0, W] in paths
                hist[len(W)] += 1
    return [d, fixed, len(Q) + 1, n, sorted(hist.items())]


def known(i, Q, pre):
    out = []
    for p in [-1, *sorted({P[j] for j in Q})]:
        R = tuple(k for k in Q if P[k] != p)
        H = T[i], 65535 ^ T[i]
        if pre:
            for j in R:
                X = [
                    [
                        j,
                        *[
                            clean(S & U, tuple(k for k in R if P[k] != P[j]), 3)
                            for U in (T[j], 65535 ^ T[j])
                        ],
                    ]
                    for S in H
                ]
                if all(None not in q for q in X):
                    break
            else:
                return None
        else:
            X = [clean(S, R, 3) for S in H]
            if None in X:
                return None
        W = [trace(i, Q, X, x, p) for x in range(16)]
        assert max(map(len, W)) <= 4 + pre
        out.append([p, X])
    return out


def outages(old):
    i = old["root"]
    stocks = {f: q for d, f, q, *_ in old["attained"] if d == 2}
    outcomes = [persistent(i, *row) for row in old["attained"]]
    n = obligations(i, 2, 2)[2]
    assert n == 7 and len(stocks[True]) == obligations(i, 2, 0)[2]
    counts, short = census(i, 2, 2, lambda q: False)
    assert list(map(list, short)) == old["short"]
    works = [q for q in short if known(i, q, False)]
    q = (
        works[0]
        if works
        else stocks[False]
        if i == 51
        else [29, 35, 43, 67, 70, 77, 127, 142]
    )
    assert len(q) == n + int(not works)
    choices = [[q, known(i, q, False)], [stocks[True], known(i, stocks[True], True)]]
    assert all(v for _, v in choices)
    assert not any(
        all((S & T[j]).bit_count() == 4 for S in (T[i], 65535 ^ T[i]))
        for j in range(len(T))
    )
    return {
        "start": i,
        "hidden": outcomes,
        "short": [counts, len(short), works],
        "declared": choices,
    }


def graph():
    Z = {min(v, 65535 ^ v): j for j, v in enumerate(T)}
    assert len(Z) == len(T)
    A = [{} for _ in T]
    for i, j in combinations(range(len(T)), 2):
        x = T[i] ^ T[j]
        k = Z.get(min(x, 65535 ^ x))
        if k is not None and len({P[i], P[j], P[k]}) == 3:
            A[i][j] = A[j][i] = k
    return A


def parity():
    A = graph()
    counts = Counter(map(len, A))
    hard = [
        (j, sorted(A[j].items())) for j in range(len(T)) if (T[j] >> 1 ^ T[j] >> 9) & 1
    ]
    assert all(len(e) in (0, 2) and e == sorted((k, j) for j, k in e) for _, e in hard)
    assert all(not (T[i] >> 1 ^ T[i] >> 9) & 1 for i in (51, 78, 79))
    D = tuple(j for j in range(len(T)) if A[j] and P[j] != P[51])
    assert clean(T[51], D, 3) is None
    source = Path(__file__).with_name("rightsets_cover.cpp")
    with TemporaryDirectory() as d:
        path = Path(d) / "edges"
        check_output(["c++", "-std=c++20", "-O3", source, "-o", path])
        raw = "".join(f"{v} {w}\n" for v, w in zip(T, P, strict=True))
        data = check_output([path], text=True, input=raw)
    visits = []
    proofs = []
    for line in data.splitlines():
        i, mode, m, backs, n, *extra = map(int, line.split())
        visits.append([i, mode, m, backs, n])
        if not extra:
            continue
        E = [extra[k : k + 3] for k in range(0, len(extra), 3)]
        assert len(E) == backs and all(A[a][b] == k for a, b, k in E)
        Q = tuple(sorted({a for e in E for a in e[:2]}))
        B = {P[i], *(P[j] for j in Q), *(P[k] for _, _, k in E)}
        assert len(B) == 1 + m + len(E) and len(Q) == m
        X = [clean(h, Q, 3) for h in (T[i], 65535 ^ T[i])]
        assert None not in X
        hist = Counter()
        for x in range(16):
            W = trace(i, Q, X, x)
            assert len(W) == 4
            for loss in [-1, *sorted(B - {P[i]})]:
                paid = set(W)
                for j in W[1:]:
                    if loss != P[j]:
                        continue
                    a, b, k = next(e for e in E if j in e[:2])
                    u = b if j == a else a
                    paid.update([u, k])
                    assert loss not in (P[u], P[k])
                    sig = T[k] ^ T[u] ^ T[j]
                    assert sig in (0, 65535)
                    assert ((T[k] ^ T[u] ^ sig) >> x & 1) == T[j] >> x & 1
                hist[len(paid)] += 1
        proofs.append(
            {
                "i": i,
                "mode": mode,
                "Q": Q,
                "E": E,
                "X": X,
                "history": sorted(hist.items()),
            }
        )
    assert [r["i"] for r in proofs] == [78, 78, 79, 79]
    return {
        "degrees": sorted(counts.items()),
        "splitters": hard,
        "visits": visits,
        "one": proofs,
    }


def run():
    old = read("rightsets_windows", 60)["results"]
    return {"starts": [outages(row) for row in old], "pairs": parity()}


if __name__ == "__main__":
    emit(run)
