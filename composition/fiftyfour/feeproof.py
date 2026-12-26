"""Independent exact linear-arithmetic checks over the full nonnegative orthant."""

import z3

from ..fortyseven.common import get
from ._warmfees import types
from .feeplanes import families


def run(times, inputs):
    result = get("feeplanes", inputs)
    r, w, p = z3.Reals("release waiver preload")
    solver = z3.Solver()
    solver.add(r >= 0, w >= 0, p >= 0)
    checks = []

    def test(name, formula, answer=False):
        solver.push()
        solver.add(formula)
        code = solver.check()
        assert code == (z3.sat if answer else z3.unsat), (
            name,
            code,
            solver.model() if code == z3.sat else None,
        )
        solver.pop()
        checks.append([name, int(answer)])

    for k, L in families(inputs).items():
        terms = [
            z3.And([b + i * r + j * w + h * p <= 18 for b, i, j, h in B])
            for a, u, c, B, W in L
        ]
        study = result["regions"][k]
        for m in range(6):
            name = f"{k}-{m}"
            A = [
                (q, u, c) for q, (a, u, c, _, _) in zip(terms, L, strict=True) if a <= m
            ]

            def can(e, rule, A=A):
                return z3.Or([q for q, u, c in A if u <= e and rule(c)])

            def loss(rule, A=A, can=can):
                # If an excluded row works and no allowed row of equal or
                # lower price works, the allowed rule is strictly worse.
                return z3.Or(
                    [
                        z3.And(
                            z3.Or([q for q, u, c in A if u == e and not rule(c)]),
                            z3.Not(can(e, rule)),
                        )
                        for e in sorted({u for q, u, c in A if not rule(c)})
                    ]
                )

            strict = loss(lambda c: types(c).bit_count() <= 1)
            triple = loss(lambda c: types(c).bit_count() <= 2)
            X = study["permit"][m]
            test([name, "pure"], strict, X["pure"] is not None)
            test([name, "two"], triple, X["pair"] is not None)
            all_three = z3.And(
                [can(999, lambda c, j=j: not types(c) & ~(1 << j)) for j in range(3)]
            )
            test([name, "all feasible"], z3.And(strict, all_three))
            for mask, hit in X["bans"]:
                test(
                    [name, mask],
                    loss(lambda c, mask=mask: not c & mask),
                    hit is not None,
                )
            mandatory = sum(u for u, z in X["bans"] if u not in [7, 56] and z)
            assert X["permissions"] == [mandatory]
            test([name, "together"], loss(lambda c, b=mandatory: not c & ~b))
            if k == "full":
                four = z3.And(r > 0, 3 * w > 10, w <= 6, z3.Or(r <= 1, p == 0))
                five = z3.And(r > 0, w > 5, w <= 6, z3.Or(r <= 2, p <= 1), z3.Not(four))
                test([name, "mixture"], strict != z3.And(m == 2, z3.Or(four, five)))
                if m == 2:
                    for q, formula in [(4, four), (5, five)]:
                        test(
                            [name, "exact", q],
                            z3.And(
                                formula,
                                z3.Or(
                                    z3.Not(can(q, lambda c: True)),
                                    can(q - 1, lambda c: True),
                                ),
                            ),
                        )
                late = z3.Or(
                    z3.And(m <= 1, r > 0, 3 * w > 10, 3 * w <= 11),
                    z3.And(m == 2, r > 2, p > 1, 3 * w > 10, w <= 6),
                )
                test([name, "timing"], loss(lambda c: not c & 56) != late)
                test([name, "waiver"], loss(lambda c: not c & 16) != late)
            if k == "groups" and m == 0:
                zone = z3.And(r > 0, 2 * w > 1, w <= 1, z3.Or(w + r <= 2, w + p <= 2))
                test([name, "seven"], strict != zone)
            if k == "drop" and m == 1:
                zone = z3.And(
                    r > 0,
                    r + w > 2,
                    w + p <= 2,
                    z3.Or(r <= 1, z3.And(r <= 2, r + w <= 3, p > 1)),
                )
                test([name, "all three types"], triple != zone)
    return checks
