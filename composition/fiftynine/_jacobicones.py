"""Look for terminal cone certificates for three downstream errors."""

from functools import cache

from ..fiftythree._serial import graph


def check():
    import z3 as z

    G, R = graph(3, True)
    p, u, v, d, w = z.Reals("p u v d w")
    X, Y = 9 + u, 8 + v

    @cache
    def low(j, pairs):
        f, b, A = G[j]
        assert f < 2
        if b >= 0:
            return 0
        return min(max(low(k, pairs) + (9, 8, pairs)[s] for k, r in L) for s, L in A)

    assert all(
        low(j, 17) == low(j, 500) < 500 for j, (f, b, A) in enumerate(G) if f < 2
    )
    assert [low(i, 17) for i in R[:2]] == [92, 101]

    sizes = []

    def test(mode):
        @cache
        def term(m, n, x, r):
            base = m + n * p + ((u, v, 4)[r] if r != -1 else 0)
            return base + x * d <= w

        @cache
        def node(j, m, n, x, y):
            f, b, A = G[j]
            assert f == 2

            def pay(m, n, r):
                return term(m, n, max(x, y - 1), r)

            if b >= 0:
                return pay(m, n, -1)

            def value(a, k, r):
                mm = m + (9, 8, 0)[a]
                nn = n + int(a == 2)
                if r == -2:
                    return pay(mm + low(k, 17), nn, a)
                return node(
                    k,
                    mm,
                    nn,
                    x + int(r == 0 and mode != "plain"),
                    y + int(r == 1 and mode == "common"),
                )

            return z.Or(*(z.And(*(value(a, k, r) for k, r in L)) for a, L in A))

        result = node(R[2], 0, 0, 0, 0)
        sizes.append([mode, node.cache_info().currsize, term.cache_info().currsize])
        node.cache_clear()
        term.cache_clear()
        return result

    def prove(*clauses):
        s = z.SolverFor("QF_LRA")
        s.add(p >= 17, u >= 0, v >= 0, d >= 0, *clauses)
        ans = s.check()
        if ans == z.sat:
            return ["sat", str(s.model())]
        return str(ans)

    plain = test("plain")
    mark = test("mark")
    high = d >= 2 * p - 25
    flags = prove(plain, w < 7 * p - 2, z.Or(w < X + 100, w < Y + 100))
    budget = prove(mark, w < 7 * p, high, z.Or(w < X + 101, w < Y + 101))
    tail = prove(mark, high, w < 7 * p, z.Not(test("common")))
    return {"flags": flags, "budget": budget, "tail": tail, "sizes": sizes}
