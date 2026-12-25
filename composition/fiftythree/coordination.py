"""Local curves and simultaneous signed-unit moves on the two supplied slices."""

from itertools import combinations, product
from math import comb, isqrt

import sympy as sp

from .. import jones_degree as jd
from ..campaign53_pilot import fixture, letters
from ..twentytwo import all_masks


def boxes(formal):
    # Necessary conditions only. Omitted coordinates cannot repair them.
    B = 4456449
    A, O, *_ = all_masks.params(32, 0, 0, 0)
    if not formal:
        A = 1
    motion = (-1, 0, 1)
    NF = [
        (n, f)
        for n, f in product((1, 2, 3), (16, 17, 18))
        if 32 * (n + 1) ** 2 + 1 == f * f
    ]
    assert NF == [(2, 17)]
    E = []
    for a, e, do in product([A + i for i in motion], (31, 32, 33), motion):
        if not formal and do:
            assert isqrt(B) ** 2 < B
            continue
        if e**3 * (e + 2) * (a + 1) ** 2 + 1 == ((O + do) ** 2 if formal else B):
            E.append([a - A, e, do])
    assert E == [[0, 32, 0]]
    targets = [4, 6, 9] + ([] if formal else [10])
    records = []
    for label in targets:
        screen = []
        for l, p, dm, b, t, z in product(
            (0, 1, 2), (2, 3, 4), motion, range(2), range(2), (8, 9, 10)
        ):
            if label != 10 and all((A - 1) * i + 1 != l for i in range(2)):
                continue
            if label != 9 and (A * A - 1) * l * l + 1 != (A + dm) ** 2:
                continue
            if p + l * (A - 3) + b * (6 * A - 10) != A + dm:
                continue
            if z + p * l * (A - p) + t * (6 * A - 10) != p * (A + dm):
                continue
            screen.append([l, p, dm, b, t, z])
        assert screen == [[1, 3, 0, 0, 0, 9]]
        # Small Q7 fixes u=1. At XXII the separation of r y^2
        # under simultaneous changes fixes y,r,u (see the proof).
        X = 2 * A * A - 1
        tail = []
        for dy, dx, ds, dq in product(motion, repeat=4):
            q = 16 + dq
            if formal:
                if dy:
                    continue
                y = 2 * A
                s = 1 + ds
            else:
                y = 5 + dy
                s = ds
                if s < 0 or dx > 0:  # x+c=1
                    continue
            if label != 4 and dq:
                continue
            if label != 6 and (A * A - 1) * y * y + 1 != (X + dx) ** 2:
                continue
            if q + y * (A - 4) + s * (8 * A - 17) != X + dx:
                continue
            tail.append([dy, dx, ds, dq])
        assert tail == [[0] * 4]
        records.append([label, screen, tail])
    return [NF, E, records]


def local(formal):
    A, O, *_ = all_masks.params(32, 0, 0, 0)
    u = sp.Symbol("U", positive=True)
    env = fixture()
    if formal:
        H = A + u**2 * (u**2 - A)
        x = 2 * A * A - 1
        env.update(
            a=A,
            c=sp.cancel((2 * H**2 - 1 - x) / u),
            d=(H - 1) / (4 * A),
            m=A,
            o=O,
            r=sp.Symbol("R", positive=True),
            s=1,
            u=u,
            v=2 * A - 3,
            x=x,
            y=2 * A,
        )
    else:
        env.update(o=sp.sqrt(4456449))
    subs = {s: env[str(s)] for s in jd.INPUTS}
    names = letters.replace("k", "")
    J = (
        sp.Matrix(jd.ORIGINAL)
        .jacobian([q for q in jd.INPUTS if q != jd.k])
        .xreplace(subs)
    )
    supports = []
    for j in range(14):
        rows = ""
        for i, k in enumerate(names):
            e = J[j, i]
            if not e:
                continue
            if formal:
                # r is positive and enters each nonzero partial as one power.
                p = sp.Poly(sp.cancel(e.subs(env["r"], 1)).as_numer_denom()[0], u)
                assert abs(p.LC()) * 2**1440 > sum(map(abs, p.all_coeffs()[1:]))
            rows += k
        supports.append(rows)
    columns = "hjfeoxrvmlcnsp" if formal else "aefhjlmnopquvx"
    assert all(env[c] != 0 for c in columns)
    active = "".join(c for c in names if env[c] == 0)
    if not formal:
        assert J[:, [names.index(c) for c in columns]].det() == 163200 * env["o"]
    else:
        # The first block in h,j has determinant -1. Every subsequent
        # pivot row has zeros in the still unprocessed columns.
        assert J[:2, [names.index(c) for c in "hj"]].det() == -1
        pending = set(columns) - set("hj")
        for j, c in zip(
            [10, 9, 14, 12, 3, 4, 5, 6, 7, 8, 11, 13], "lmpnfeoxrvcs", strict=True
        ):
            assert set(supports[j - 1]) & pending == {c}
            pending.remove(c)
    minima = {4: 2, 6: 3, 9: 3}
    if not formal:
        minima.update({7: 2, 10: 4})
    proof = []
    for j, k in minima.items():
        rejects = 0
        exceptions = []
        for d in range(1, k):
            for P in combinations(names, d):
                cnt = [len(set(t) & set(P)) for t in supports]
                if not cnt[j - 1] or any(
                    h == 1 for i, h in enumerate(cnt, 1) if i != j
                ):
                    rejects += 1
                else:
                    K = J[:, [names.index(p) for p in P]]
                    assert K.rank() == K[[i for i in range(14) if i != j - 1], :].rank()
                    exceptions.append("".join(P))
        assert rejects + len(exceptions) == sum(comb(25, r) for r in range(1, k))
        proof.append([j, k, rejects, exceptions])
    return [columns, active, supports, proof]


def cubes():
    # Coordinates are residual increments relative to each supplied base.
    # A formula in the real small cube uses u=1+s7, x=1-s6 and
    # c=(H-x)/u+s11, where H=sqrt(1+4(D^2-1)).
    # Verify the formulas symbolically before using strict signs on the box.
    b = sp.symbols("b1:15", nonnegative=True)

    def F(env):
        return jd.constraints(tuple(sp.sympify(env[s]) for s in letters))

    for formal in (False, True):
        A, O, *_ = all_masks.params(32, 0, 0, 0)
        base = fixture()
        if formal:
            U, R, C, D = sp.symbols("U R C D", positive=True)
            base.update(
                a=A,
                m=A,
                c=C,
                d=D,
                u=U,
                r=R,
                s=1,
                y=2 * A,
                x=2 * A * A - 1,
                v=2 * A - 3,
                o=O,
            )
        else:
            base["o"] = sp.sqrt(4456449)
        row = base.copy()
        for i, c in [
            (1, "w"),
            (2, "g"),
            (3, "f"),
            (8, "v"),
            (12, "b"),
            (13, "s"),
            (14, "t"),
        ]:
            row[c] += b[i - 1]
        row["e"] += b[3]
        a = base["a"]
        B = row["e"] ** 3 * (row["e"] + 2) * (a + 1) ** 2 + 1
        row["o"] = sp.sqrt(B) + b[4]
        changes = {
            1: 9 * b[0],
            2: 14 * b[1],
            3: -b[2] * (34 + b[2]),
            4: -b[3],
            5: -b[4] * (2 * sp.sqrt(B) + b[4]),
            8: b[7],
            12: (6 * a - 10) * b[11],
            13: (8 * a - 17) * b[12],
            14: (6 * a - 10) * b[13],
        }
        if formal:
            row["x"] += b[5]
            row["c"] += b[10] - b[5] / U
            row["s"] += b[5] / (8 * A - 17)
            row["r"] += b[6]
            row["i"] += b[9]
            row["m"] += b[8]
            row["b"] += b[8] / (6 * A - 10)
            row["t"] += 3 * b[8] / (6 * A - 10)
            changes.update(
                {
                    6: -b[5] * (2 * base["x"] + b[5]),
                    7: 16 * base["y"] ** 4 * (a * a - 1) * b[6] * (2 * R + b[6]),
                    9: -b[8] * (2 * a + b[8]),
                    10: (a - 1) * b[9],
                    11: -U * b[10] * (2 * (base["x"] + C * U) + U * b[10]),
                }
            )
        else:
            row["x"] -= b[5]
            row["s"] += b[5] / 9
            row["u"] += b[6]
            u = row["u"]
            h = sp.sqrt(1 + 4 * ((1 + u**2 * (u**2 - 1)) ** 2 - 1))
            row["c"] = (h - row["x"]) / u + b[10]
            row["m"] -= b[8]
            row["l"] -= b[9]
            row["v"] += b[9]
            row["b"] += b[8] / 4 + b[9] / 2
            row["t"] += 3 * b[8] / 4 + 3 * b[9] / 2
            changes.update(
                {
                    6: b[5] * (2 - b[5]),
                    7: -b[6] * (2 + b[6]),
                    9: b[8] * (2 - b[8]),
                    10: b[9],
                    11: -u * b[10] * (2 * h + u * b[10]),
                }
            )
        for i, (before, after) in enumerate(zip(F(base), F(row), strict=True), 1):
            assert sp.cancel(after - before - changes[i]) == 0, (
                formal,
                i,
                sp.cancel(after - before - changes[i]),
            )
        yield [[i, str(changes[i])] for i in range(1, 15)]


def run(times, inputs):
    return {
        "small": [boxes(False), local(False)],
        "integer": [boxes(True), local(True)],
        "faces": list(cubes()),
    }
