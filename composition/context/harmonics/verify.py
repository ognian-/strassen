"""Exact coefficient checks. Use python3 -B verify.py [path/to/strassen]."""

import ast
import json
import sys
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]).expanduser()
sys.path.insert(0, str(ROOT))
from composition.fortynine.families import family


def plus(*rows):
    return tuple(map(sum, zip(*rows, strict=True)))


def mul(t, row):
    return tuple(t * x for x in row)


def unit(n, i):
    return tuple(int(i == j) for j in range(n))


def dyad(u, v):
    return tuple(a * b for a in u for b in v)


def prodrows(slots):
    return [dyad(u, v) for u, v in slots]


def basis(rows):
    # Each stored vector includes its expression in the original rows.
    piv = {}

    def reduce_row(row, coeff):
        v = list(map(Q, row))
        for k, (b, d) in piv.items():
            f = v[k]
            if f:
                v = [x - f * y for x, y in zip(v, b)]
                coeff = plus(coeff, mul(-f, d))
        return v, coeff

    for i, r in enumerate(rows):
        v, co = reduce_row(r, unit(len(rows), i))
        if any(v):
            k = next(k for k, x in enumerate(v) if x)
            piv[k] = mul(1 / v[k], v), mul(1 / v[k], co)

    def express(row):
        v, c = reduce_row(row, (0,) * len(rows))
        assert not any(v)
        answer = mul(-1, c)
        assert tuple(row) == plus(*(mul(x, y) for x, y in zip(answer, rows)))
        return answer

    return len(piv), express


def rank(rows):
    return basis(rows)[0]


def rotate(slot, sign=1):
    a, b = slot

    # Multiply u by 1+sign*i and w by 1-sign*i in the notes.
    def turn(vec, s):
        return tuple(
            v for x, y in zip(vec[::2], vec[1::2]) for v in (x + s * y, y - s * x)
        )

    return turn(a, sign), turn(b, -sign)


def opposite(slot):
    a, b = slot
    return tuple(
        t
        for x, y in zip(a[::2], a[1::2])
        for z, h in zip(b[::2], b[1::2])
        for t in (x * z - y * h, -x * h - y * z)
    )


def targets(a, c, K=(1, 0, 0, 1)):
    return [
        plus(
            *(
                mul(K[2 * h + k], dyad(unit(2 * a, 2 * i + h), unit(2 * c, 2 * j + k)))
                for h, k in product(range(2), repeat=2)
            )
        )
        for i, j in product(range(a), range(c))
    ]


def flatten(n, d):
    return tuple(d.get((i, h), 0) for i in range(n) for h in range(2))


def read():
    tree = ast.parse((ROOT / "hub_composition.py").read_text())
    (raw,) = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "STRASSEN"
    ]

    def form(f, trans=False):
        return tuple(
            f.get((j, i) if trans else (i, j), 0) for i, j in product((1, 2), repeat=2)
        )

    slots = [(form(u), form(v, True)) for u, v, _ in raw]
    rec = [form(w) for _, _, w in raw]
    assert [
        plus(*(mul(q[k], r) for q, r in zip(rec, prodrows(slots)))) for k in range(4)
    ] == targets(2, 2)
    return slots


I = (1, 0, 0, 1)
J = (0, -1, 1, 0)
F = (1, 0, 0, -1)


def mm(X, Y):
    a, b, c, d = X
    e, f, g, h = Y
    return a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h


def tr(X):
    a, b, c, d = X
    return a, c, b, d


def inv(X):
    a, b, c, d = X
    return mul(Q(1, a * d - b * c), (d, -b, -c, a))


def twist(slots, V=I, Winv=I):
    # U=I. A'=A V^{-1}, B'=V B W^{-1}. Right operand stored by column.
    return [(mm(u, tr(inv(V))), mm(mm(Winv, v), V)) for u, v in slots]


def adj(G):
    a, b, _, c = G
    return [dyad(unit(4, k), (-b, -c, a, b)) for k in range(4)]


def extra(slots, forms):
    m = prodrows(slots)
    return rank(m + forms) - rank(m)


def name(row):
    return [int(x) if int(x) == x else str(x) for x in row]


def square():
    A = targets(2, 2)
    B = targets(2, 2, J)
    std = read()
    direct = [
        (unit(4, 2 * i + h), unit(4, 2 * j + h))
        for i, j, h in product(range(2), repeat=3)
    ]
    assert rank(A + B + targets(2, 2, F) + targets(2, 2, mm(J, F))) == 16
    data = {}
    for label, slots in (
        ("direct", direct),
        ("Strassen", std),
        ("twisted", twist(std, J)),
    ):
        assert extra(slots, A) == 0
        r = len(slots)
        k = rank(list(map(opposite, slots)))
        assert (r, k) == ((8, 4) if label == "direct" else (7, 3))
        assert extra(slots, B) == 4
        expected = {"direct": 4, "Strassen": 4, "twisted": 3}[label]
        assert extra(slots, adj(I)) == expected
        for subset in combinations(range(r), 4):
            new = slots + [rotate(slots[i]) for i in subset]
            if not extra(new, B):
                break
        assert extra(new, B) == 0 and len(new) == 8 + k
        cert = {
            "rotate_one_based": [1 + i for i in subset],
            "slots": [[name(u), name(v)] for u, v in new],
        }
        _, solve = basis(prodrows(new))
        cert["AB"] = [name(solve(b)) for b in A]
        cert["AJB"] = [name(solve(b)) for b in B]
        data[label] = cert
        print(
            label,
            "r,k =",
            r,
            k,
            "rotate",
            cert["rotate_one_based"],
            "add for adjoint",
            expected,
        )
        if label == "twisted":
            assert new[0][1] == (0, -1, 1, 0)
            for i in range(4):
                if extra(new, [adj(I)[i]]):
                    new.append((unit(4, i), (0, -1, 1, 0)))
            assert len(new) == 14 and extra(new, adj(I) + A + B) == 0
            assert rank(A + B + adj(I)) == 12
            cert["joint_slots"] = [[name(u), name(v)] for u, v in new]
            _, solve = basis(prodrows(new))
            AT = [
                tuple(r[4 * i + k] for i in range(4) for k in (0, 2, 1, 3)) for r in A
            ]
            cert["joint_outputs_AB_AJB_ABt"] = [name(solve(b)) for b in A + B + AT]
        if label == "direct":
            assert extra(direct, adj(I) + adj((1, 0, 0, 2))) == 4
    return data


def metric_checks():
    old = read()
    H = (1, 0, 0, 2)
    K = (2, 1, 1, 2)
    checks = [(I, (0, 1, 1, 0)), (I, (0, 1, 1, 1)), (I, I), ((1, 1, 2, 3), I)]
    prices = [extra(twist(old, v, w), adj(I) + adj(H)) for v, w in checks]
    assert prices == [5, 6, 7, 8]
    print("two metrics: extra at four fixed presentations", prices)
    for G in [I, H, K, (3, -1, -1, 2)]:
        assert extra(twist(old, mm(J, G)), adj(G)) == 3
        assert extra(old, adj(G)) == 4
        assert rank(targets(2, 2) + targets(2, 2, J) + adj(G)) == 12
    assert rank(targets(2, 2) + adj(I) + adj(H) + adj(K)) == 16
    assert rank(targets(2, 2) + targets(2, 2, J) + adj(I) + adj(H)) == 16
    assert extra(twist(old, J), adj(I) + adj(H)) == 5
    assert extra(old, adj(I) + adj(H)) == 7
    print("one, two, three independent metrics: tested example costs 10, 12, 16")


def label_family(ts):
    # A local rule for adding one rotated product per site and two per pair.
    n = len(ts)
    old = {}
    for tag, a, b, _ in family(ts):
        old[tag] = flatten(n, a), flatten(n, b)
    new = {}
    for i, t in enumerate(ts):
        new["p", i] = rotate(old["P", i], 1 if t != 1 else -1)
    for i, j in combinations(range(n), 2):
        s, t = ts[i], ts[j]
        m = Q(1 + s * t, s - t)
        new["s", i, j] = rotate(old["S", i, j])
        new["l", i, j] = rotate(old["L", i, j], 1 if m != -1 else -1)
    return {(tag[0], *(ts[i] for i in tag[1:])): v for tag, v in {**old, **new}.items()}


def rectangles():
    for ts in [
        (0,),
        (0, 1),
        (0, 1, -1),
        (0, 1, 2, -1),
        (-1, 0, 1, 2, 3),
        (0, 1, 2, 3, 4, 5),
    ]:
        n = len(ts)
        fam = label_family(ts)
        orig = [v for t, v in fam.items() if t[0].isupper()]
        full = list(fam.values())
        r = n * (3 * n + 1) // 2
        k = n * (n + 1) // 2
        assert rank(prodrows(orig)) == r and extra(orig, targets(n, n)) == 0
        assert rank(list(map(opposite, orig))) == k
        assert rank(prodrows(full)) == r + n * n == len(full)
        assert extra(full, targets(n, n) + targets(n, n, J)) == 0
        for ell in range(n):

            def drop(v, ell=ell):
                return v[: 2 * ell] + v[2 * ell + 2 :]

            projected = {
                key: (drop(x), drop(y))
                for key, (x, y) in fam.items()
                if ts[ell] not in key[1:]
            }
            assert projected == label_family(ts[:ell] + ts[ell + 1 :])
        print(
            "XLIX",
            ts,
            "fixed",
            r,
            "opposite",
            k,
            "rotations",
            len(full),
            "deletions",
            n,
        )


def d4():
    # r^i f^j. The Fourier inverse is tested by reading all group deltas.
    group = list(product(range(4), range(2)))

    def op(g, h):
        i, j = g
        k, l = h
        return (i + (-1) ** j * k) % 4, (j + l) % 2

    def rho(g):
        i, j = g
        return mm([I, J, mul(-1, I), mul(-1, J)][i], [I, F][j])

    def chars(g):
        i, j = g
        return tuple(a**i * b**j for a, b in product([1, -1], repeat=2))

    def invert(ch, M):
        return tuple(
            Q(
                sum(x * y for x, y in zip(ch, chars(g)))
                + 2 * sum(x * y for x, y in zip(M, rho(g))),
                8,
            )
            for g in group
        )

    for g, h, l in product(group, repeat=3):
        ch = tuple(x * y * z for x, y, z in zip(chars(g), chars(h), chars(l)))
        r = mm(mm(rho(g), rho(h)), rho(l))
        assert invert(ch, r) == unit(8, group.index(op(op(g, h), l)))
    for g, h in product(group, repeat=2):
        invh = next(l for l in group if op(h, l) == (0, 0))
        v = invert(
            tuple(x * y for x, y in zip(chars(g), chars(h))), mm(rho(g), tr(rho(h)))
        )
        assert v == unit(8, group.index(op(g, invh)))
    prices = [extra(twist(read(), rho(g)), adj(I)) for g in group]
    assert [g for g, p in zip(group, prices) if p == 3] == [(1, 0), (3, 0)]
    print("square group: 512 inserted products, 64 correlations, costs", prices)


if __name__ == "__main__":
    assert __debug__
    data = square()
    metric_checks()
    d4()
    rectangles()
    path = Path(__file__).with_name("certificates.json")
    doc = json.dumps(data, indent=2) + "\n"
    if "--save" in sys.argv:
        path.write_text(doc)
    else:
        assert json.loads(path.read_text()) == data
    print("All checks passed.")
