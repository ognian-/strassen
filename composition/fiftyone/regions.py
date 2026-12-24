"""Integer units on the original denominator. Exact strict terminal improvement."""

import json

import z3


def run(times, inputs):
    S, panels = json.loads((inputs / "phase.json").read_text())
    out = []
    best = None
    for marks, A, B in panels:
        x, y, h = z3.Ints("x y h")

        def expr(t, x=x, y=y):
            return [z + (i // 4) * x + (i % 4) * y for i, z in enumerate(t) if z >= 0]

        F = [z3.Or([v > h for v in expr(t)]) for t in A]
        F.append(z3.Or([z3.And([v <= h for v in expr(t)]) for t in B]))
        u, v = z3.Ints("u v")
        solver = z3.Optimize()
        solver.add(*F, u >= x, u >= -x, v >= y, v >= -y)
        if best is not None:
            solver.add(u + v <= best)
        obj = solver.minimize(u + v)
        status = solver.check()
        assert status != z3.unknown
        if status == z3.unsat:
            continue
        model = solver.model()
        a, b = [model.eval(q).as_long() for q in (x, y)]
        best = abs(a) + abs(b)
        assert obj.lower().as_long() == best

        def value(G, a=a, b=b):
            return min(
                max(z + i // 4 * a + i % 4 * b for i, z in enumerate(t) if z >= 0)
                for t in G
            )

        assert value(A) > value(B)
        out.append([best, marks, a, b, value(A), value(B)])
    return {"unit": S, "count": len(panels), "improving": out}
