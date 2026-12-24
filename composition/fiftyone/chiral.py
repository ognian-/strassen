"""Separate legal reply functions by a threshold between them, on the full cone."""

from functools import cache

from ..fortyeight.chiral import solve


def inspect(pool, A, B):
    import z3

    x, y, z, t = z3.Reals("x y z threshold")

    @cache
    def higher(i):
        op, V = pool[i]
        if not op:
            a, b, c, d = V
            return a + b * x + c * y + d * z > t
        return (z3.Or if op > 0 else z3.And)([higher(j) for j in V])

    s = z3.SolverFor("QF_LRA")
    s.add(x >= 0, y >= 0, z >= 0, z3.Xor(higher(A[-1]), higher(B[-1])))

    def check(cap):
        status = s.check(*([y <= 17, z <= 17] if cap else []))
        assert status != z3.unknown
        if status == z3.unsat:
            return None
        m = s.model()
        w = [m.eval(a, model_completion=True).as_fraction() for a in [x, y, z]]

        @cache
        def val(i):
            op, V = pool[i]
            return (
                V[0] + sum(a * b for a, b in zip(w, V[1:]))
                if not op
                else (min if op < 0 else max)(val(j) for j in V)
            )

        a, b = val(A[-1]), val(B[-1])
        assert a != b
        return list(map(str, [*w, a, b]))

    return [len(pool), higher.cache_info().currsize, check(False), check(True)]


def run(times, inputs):
    return [
        [d, solve((2,), 4, 0, (0, d), inspect=inspect, unbounded=True)]
        for d in (1, 4, 9, 17)
    ]
