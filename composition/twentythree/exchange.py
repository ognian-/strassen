"""Actual prefix maps on the 859 chords and a fixed pair of ternary messages."""

import json
from time import perf_counter

from ..twentytwo import exchange as small
from .paths import flow, verify_maps


def add(out, key, value):
    a = (out.get(key, 0) + value) % 7
    if a:
        out[key] = a
    else:
        out.pop(key, None)


def apply(op, column):
    result = {}
    for i, x in column.items():
        for j, y in op[i].items():
            add(result, j, x * y)
    return result


def multiply(a, b):
    return [apply(a, col) for col in b]


def rank(columns):
    piv = {}
    for col in columns:
        v = col.copy()
        while v:
            j = max(v)
            if j not in piv:
                inv = pow(v[j], -1, 7)
                piv[j] = {i: x * inv % 7 for i, x in v.items()}
                break
            c = v[j]
            for i, x in piv[j].items():
                add(v, i, -c * x)
    return len(piv)


def matrix(words):
    return [{i - 1: x % 7 for i, x in flow(w).items() if x % 7} for w in words]


def stacked(first, p, q):
    n = len(first)
    return rank(
        ({i: 1} if i in p else {}) | {j + n: v for j, v in col.items() if j in q}
        for i, col in enumerate(first)
    )


def stage(op, labels, steps, inverse=False):
    # Three entries per auxiliary slot if computing actual cyclic shifts.
    # Inversion uses (1+P)^{-1}=1+3P in F_7 after the correct inverse.
    result = []
    for i, col in enumerate(op):
        for k in range(steps):
            image = {}
            for j, x in col.items():
                add(image, j * steps + k, x)
                if inverse:
                    if j in labels:
                        add(image, j * steps + k, 3 * x)
                elif i in labels:
                    add(image, j * steps + (k + 1) % steps, x)
            result.append(image)
    return result


def subtract(actual, expected):
    for x, e in zip(actual, expected, strict=True):
        v = x.copy()
        for i, k in e.items():
            add(v, i, -k)
        yield v


def lift(op):
    return [{3 * j + k: x for j, x in col.items()} for col in op for k in range(3)]


def swap_error(op):
    # Coordinates are (auxiliary,x,y), with the same auxiliary memory
    # at all three stages. Each middle shear exchanges the two message roles.
    def shear(v, sign):
        result = {}
        for (i, x, y), t in v.items():
            if sign < 0:
                x, y = y, x
            for key, coef in op[3 * i + y].items():
                a, b = divmod(key, 3)
                b = (b + sign * x) % 3
                add(result, (a, x, b) if sign > 0 else (a, b, x), t * coef)
        return result

    def error():
        for i in range(len(op) // 3):
            for x in range(3):
                for y in range(3):
                    v = {(i, x, y): 1}
                    for s in (1, -1, 1):
                        v = shear(v, s)
                    # Compare before the final x -> -x permutation.
                    add(v, (i, (-y) % 3, x), -1)
                    yield v

    return rank(error())


def experiment(a, b, ai, bi, p, q):
    n = len(a)
    A = multiply(b, a)
    I = [{i: 1} for i in range(n)]
    if multiply(a, ai) != I or multiply(b, bi) != I:
        raise ArithmeticError("inverse")
    phi = multiply(stage(b, q, 1), stage(a, p, 1))
    inverse = multiply(stage(ai, p, 1, True), stage(bi, q, 1, True))
    if multiply(phi, inverse) != I or multiply(inverse, phi) != I:
        raise ArithmeticError("price inverse")
    psi = multiply(stage(b, q, 3), stage(a, p, 3))
    normal = multiply(psi, lift(inverse))
    shifted = rank(subtract(psi, lift(A)))
    corrected = rank(subtract(normal, lift(I)))
    plain = rank(subtract(phi, A))
    # Independent character computation over F7. A^{-1}E(t) is
    # t(P+V)+t^2 VP, V=C1^{-1} Q C1.
    v = multiply(ai, [{j: y for j, y in col.items() if j in q} for col in a])

    def defect(t):
        result = []
        for i, col in enumerate(v):
            out = {}
            for j, y in col.items():
                add(out, j, (t + (t * t if i in p else 0)) * y)
            if i in p:
                add(out, i, t)
            result.append(out)
        return result

    baseline = defect(1)
    modes = []
    for t in (1, 2, 4):
        current = defect(t)
        modes.append([t, rank(current), rank(subtract(current, baseline))])
    if (modes[0][1], sum(x for _, x, y in modes), sum(y for _, x, y in modes)) != (
        plain,
        shifted,
        corrected,
    ):
        raise ArithmeticError("Fourier")
    prefix = stacked(a, p, q)
    error = [9 * plain, 3 * shifted, 3 * corrected]
    exchange = swap_error(normal)
    if max(error) > 9 * prefix or exchange > 3 * error[2]:
        raise ArithmeticError("stack bound")
    return dict(
        raw=len(p | q),
        prefix=prefix,
        individual=len(p) + len(q),
        modes=modes,
        error=error,
        exchange=exchange,
        entries=[sum(map(len, m)) for m in (phi, inverse, psi, normal)],
    ), normal


def run(times, inputs):
    started = perf_counter()
    maps = json.loads((inputs / "paths.json").read_text())["geometry"]["maps"]
    maps = [[tuple(w) for w in m] for m in maps]
    verify_maps(maps)
    r, s, t, z = map(matrix, maps)
    n = len(r)
    p = {0, 441, 444}

    def support(op):
        return {j for i in p for j in op[i]}

    q, h = map(support, (r, s))
    final = multiply(s, r)
    if final != multiply(t, s) or any(len(col) != 1 for col in final):
        raise ArithmeticError("common endpoint")
    if {j for i in q for j in final[i]} != h:
        raise ArithmeticError("transport")
    data = []
    seen = {}
    for k, w in (("same", p), ("mirror", q), ("section", h), ("union", q | h)):
        for order, ops in enumerate(((r, s, r, z), (s, t, z, t))):
            report, normal = experiment(*ops, p, w)
            seen[k, order] = normal
            data.append([k, order, report])
    if seen["mirror", 0] != seen["section", 1]:
        raise ArithmeticError("coherent projection")
    times["large"] = perf_counter() - started
    started = perf_counter()
    # Full dense 9x9 XXII control for each scalar incidence type.
    tiny = []
    for i in (0, 1):
        for j in (0, 1):
            row, _ = experiment(*[[{0: 1}]] * 4, {0} if i else set(), {0} if j else set())
            key = (i, j, False)
            err = small.products(key, 1)[1]
            extra = small.exchanged(key, key, key)
            if row["error"] != err or row["exchange"] != extra:
                raise ArithmeticError("small control")
            tiny.append([i, j, err, extra])
    times["small"] = perf_counter() - started
    return dict(
        field=7,
        chords=n,
        workspace=9 * n,
        supports=[[i + 1 for i in sorted(w)] for w in (p, q, h)],
        cases=data,
        tiny=tiny,
    )
