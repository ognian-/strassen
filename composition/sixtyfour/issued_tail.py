"""Pay all paths and test all individual deletions, including adjacent holes."""

from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty.glue import rank
from ..sixtytwo.issued_hints import choices, menu, priced
from ..sixtytwo.issued_pairs import (
    additional,
    complete,
    inspect,
    lift,
    read,
    signature,
    xors,
)
from ._write import emit
from .issued_orbit import CODE, stock


def expand(T):
    """The all-pairs screen records just ten successful pairs per row. Recreate overflow."""
    for r, row in enumerate(T):
        a, b = row["pair"]
        V = row["sample"]
        if len(V) < 2 * row["completed"]:
            code = CODE.replace("Z hit=full;", f"Z hit=Z(1)<<{r};").replace(
                "done<=10", "done<=1000"
            )
            code = code.replace(
                "for(p=0;p<13;p++)for(q=p+1;q<13;q++)test(group[r++]);",
                f"p={a};q={b};test(group[{r}]);",
            )
            with TemporaryDirectory() as d:
                path = Path(d) / "one"
                check_output(
                    [
                        "g++",
                        "-x",
                        "c++",
                        "-",
                        "-std=c++20",
                        "-march=native",
                        "-O3",
                        "-o",
                        path,
                    ],
                    text=True,
                    input=code,
                )
                t = [
                    int(x)
                    for x in check_output([path], text=True, input=stock()).split()
                ]
            assert t[:7] == [
                a,
                b,
                *[row[k] for k in ("first", "visited", "cheap", "rank", "completed")],
            ]
            assert t[7:77] == row["miss"] and t[77 : 77 + len(V)] == V
            V = t[77:]
        assert len(V) == row["completed"] * 2
        for u, v in zip(V[::2], V[1::2], strict=True):
            yield a, b, u, v


def run():
    T = read("issued_orbit", 64)
    assert sum(bool(t["completed"]) for t in T) < 12
    far, (G, D, z, _, _) = menu(True)
    H = inspect(G, D, z)[0] + additional(G)
    old = read("issued_reach", 63)
    pairs = list(combinations(range(15), 2))
    near = {(i, j): choices(G, D, z, i, j, 8) for i, j in pairs if i in G[j]}
    assert len(near) == 35

    def validate(W, tails):
        assert sorted((i, j) for i, j, V in tails) == pairs
        prices = []
        for i, j, V in tails:
            n = 14 if i in G[j] else 16
            assert len(V) <= 4
            P = [*W, *V]
            for w in P:
                assert not {i, j} & set(w) and all(
                    y in G[x] for x, y in pairwise([*w, w[0]])
                )
            Y = [signature(w, D) & (z[i] | z[j]) for w in P]
            assert complete(Y, n)
            assert all(rank(Y[:h] + Y[h + 1 :]) == n for h in range(len(P)))
            prices.append(sum(map(len, P)))
        return sorted(Counter(prices).items())

    control = validate(old["prefix"], old["tails"])
    assert control[-1][0] == 392
    data = []
    winners = []
    witness = None
    for a, b, u, v in expand(T):
        W = list(old["prefix"])
        for j, k in ((a, u), (b, v)):
            W[j] = lift(G, H[k // 16384], k % 16384)
        R = [signature(w, D) for w in W]
        assert all(len(w) == 28 and min(w) >= 15 for w in W)
        Y = {(i, j): [s & (z[i] | z[j]) for s in R] for i, j in pairs}
        r = {p: rank(Y[p]) for p in near}
        t = {"changes": [a, b, u, v], "rank": sorted(Counter(r.values()).items())}
        data.append(t)
        L = []
        for p in sorted(near, key=lambda p, r=r: (r[p], p)):
            V = priced(Y[p], 14, near[p], 24)
            if not V:
                t["fail"] = [*p, r[p]]
                break
            L.append([*p, V])
        else:
            t["near"] = sorted(Counter(sum(map(len, V)) for i, j, V in L).items())
            winners.append((len(data) - 1, xors(R)))
            if witness is None:
                for i, j in pairs:
                    if i not in G[j]:
                        U = far(i, j, Y[i, j])
                        assert U
                        L.append([i, j, U])
                prices = validate(W, L)
                assert prices[-1][0] == 388
                witness = {
                    "row": len(data) - 1,
                    "prices": prices,
                    "prefix": W,
                    "tails": sorted(L),
                }
    hidden = []
    for (i, u), (j, v) in combinations(winners, 2):
        bad = [[x, y] for x, y in pairs if x not in G[y] and (u ^ v) & (z[x] | z[y])]
        hidden.append([i, j, len(bad), bad[:1]])
    return {
        "control": control,
        "data": data,
        "winners": [i for i, t in winners],
        "hidden": hidden,
        "witness": witness,
    }


if __name__ == "__main__":
    emit(run)
