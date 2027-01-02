"""Duration, marked order and a common physical continuation on the eight products."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

from ..fiftyseven.movement import read
from ._write import emit


def run():
    A, B = read("waves_product", 62)["cuts"]
    codes = [v["codes"] for v in read("waves_exact", 61)["groups"][0]]
    assert read("waves_cut", 63)["edges"] == 116
    arcs = []
    for x in range(8):
        m = A[x], B[x]
        s = B[A[x]], A[B[x]]
        assert s[0] != s[1]

        def mod(a, b, x=x, m=m, s=s):
            i, j = a, b
            return [
                int("1" in codes[x][u][:1] + codes[m[z]][u][1:i] + codes[s[z]][u][j:])
                for z in range(2)
                for u in range(243)
            ]

        def density(i, x=x, m=m, s=s):
            return [
                [
                    sum(
                        map(
                            int,
                            codes[x][u][:1] + codes[m[z]][u][1:i] + codes[s[z]][u][i:],
                        )
                    )
                    for u in range(243)
                ]
                for z in range(2)
            ]

        sums = [density(i) for i in range(1, 7)]
        for i in range(1, 6):

            def delta(W):
                return [a - b for a, b in zip(*W)]

            u, v = map(delta, sums[i - 1 : i + 1])
            rays = [(a, b) for a, b in zip(u, v) if a or b]
            roots = sorted({str(Q(a, a - b)) for a, b in rays if a * b < 0})
            both = mod(i + 1, i)
            bad = next(
                (k for k, (a, b) in enumerate(zip(u, v)) if (a or b) and a * b >= 0),
                None,
            )
            rank = len({(Q(a, b) if b else None) for a, b in rays})
            arcs.append(
                [
                    x,
                    i,
                    len(rays),
                    sum(a != b for a, b in zip(both[:243], both[243:])),
                    bad,
                    roots,
                    min(2, rank),
                ]
            )

    def act(x, w):
        for op in w:
            x = (A if op == "A" else B)[x]
        return x

    # Request a disconnected next product with the SAME trit, after the
    # order is hidden or exposed. A diagnostic read need not achieve this.
    starts = {(B[A[x]], A[B[x]]) for x in range(8)}
    price = []
    for x, y in sorted(starts):
        names = {(x, y): ""}
        for t in range(64):
            prev = len(names)
            for (p, q), w in list(names.items()):
                for v in ("A", "B"):
                    names.setdefault((act(p, v), act(q, v)), w + v)
            if len(names) == prev:
                break
        hist = Counter()
        examples = {}
        for i in range(243):
            legal = [
                w
                for (p, q), w in names.items()
                if "1" in codes[p][i] and "1" in codes[q][i]
            ]
            known = [
                next(
                    (w for (p, q), w in names.items() if "1" in codes[(p, q)[j]][i]),
                    None,
                )
                for j in (0, 1)
            ]
            k = max(map(len, known)) if None not in known else -1
            g = len(legal[0]) if legal else -1
            h = (k, g)
            hist[h] += 1
            examples.setdefault(h, [i, known, legal[:1]])
        price.append(
            [x, y, len(names), [[*h, c, *examples[h]] for h, c in sorted(hist.items())]]
        )
    p = read("waves_order", 65)
    exact = p["clock"]["records"][0]
    # Marked counts and consecutive tetrahedral coordinates for a simultaneous mixture.
    control = []
    for a, b in product([1, 2, 4, 8], repeat=2):

        def mass(r):
            return Q(2, (2 * r + 2) * (2 * r + 3) * (2 * r + 4))

        d = (mass(52) * mass(172) - mass(53) * mass(171)) * Q(a * b, 64)
        assert d == Q(exact[6]) * Q(a * b, 64)
        control.append(
            [a, b, Q(a, 8) * 1008 + Q(b, 8) * 756 - Q(a * b, 64) * 1764, str(d)]
        )
    for row in control:
        row[2] = str(row[2])
    print(
        "cuts",
        Counter((d, f is not None, bool(z), bool(h)) for x, j, d0, h, f, z, d in arcs),
        flush=True,
    )
    print("prices", price[:1], flush=True)
    return {
        "cuts": arcs,
        "actions": price,
        "area": control,
        "origins": [
            [a["largest"][1], a["largest"][2], a["largest"][3], a["largest"][4]]
            for a in p["two"]
        ],
    }


if __name__ == "__main__":
    emit(run)
