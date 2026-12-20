"""Noncommuting character blocks on the actual escaping attachments."""

import json
from itertools import product
from time import perf_counter

from ..campaign23 import ARCHIVE
from ..twentythree.exchange import add, lift, matrix, multiply, rank, subtract
from ..twentythree.paths import flow, verify_maps

N = 859
IDENTITY = [{i: 1} for i in range(N)]
FREQUENCIES = (1, 2, 4)
ALPHABET = (1, -1, 2, -2)
SWAP = (1, -2, 1)


def chain(*ops):
    first, *rest = ops
    for op in rest:
        first = multiply(first, op)
    return first


def ident_plus(p, t):
    out = [col.copy() for col in IDENTITY]
    for j, col in enumerate(p):
        for i, v in col.items():
            add(out[j], i, t * v)
    return out


def projection(words, literal):
    # Retain the actual signed column and use its first nonzero label
    # as a dual. Disjoint supports make the two rank-one maps orthogonal.
    p = [{} for _ in range(N)]
    for w in words:
        d = flow(w)
        if literal:
            for j in d:
                p[j - 1] = {j - 1: 1}
        else:
            pivot = next(iter(d))
            scale = pow(d[pivot], -1, 7)
            p[pivot - 1] = {j - 1: c * scale % 7 for j, c in d.items() if c % 7}
    if multiply(p, p) != p:
        raise ArithmeticError("projection")
    return p


def stack(p, q):
    return rank({**a, **{j + N: y for j, y in b.items()}} for a, b in zip(p, q))


def cyclic(p):
    # IDENTITY + P times one extra cyclic step.
    op = lift(IDENTITY)
    for i, c in enumerate(p):
        for v in range(3):
            for j, x in c.items():
                add(op[3 * i + v], 3 * j + (v + 1) % 3, x)
    return op


def shear(w, op):
    def errors():
        for j in range(N):
            for x, y in product(range(3), repeat=2):
                v = {(j, x, y): 1}
                a, b = x, y
                for d in w:
                    flip = abs(d) == 2
                    sign = 1 if d > 0 else -1
                    if flip:
                        a = (a + sign * b) % 3
                    else:
                        b = (b + sign * a) % 3
                    result = {}
                    for (i, u, t), qty in v.items():
                        if flip:
                            u, t = t, u
                        for z, coef in op[3 * i + t].items():
                            k, coord = divmod(z, 3)
                            coord = (coord + sign * u) % 3
                            add(result, (k, coord, u) if flip else (k, u, coord), qty * coef)
                    v = result
                add(v, (j, a, b), -1)
                yield v

    return rank(errors())


def schedule(w, a, b):
    # Fourier basis exp(-a x-b y) on both message axes.
    modes = []
    for d in w:
        sign = 1 if d > 0 else -1
        if abs(d) == 1:
            modes.append(b)
            a = (a - sign * b) % 3
        else:
            modes.append(a)
            b = (b - sign * a) % 3
    return tuple(i for i in modes if i)


def probe(a, b, ai, bi, p, q):
    correct = multiply(b, a)
    inverse = chain(ident_plus(p, 3), ai, ident_plus(q, 3), bi)
    modes = []
    blocks = []
    for t in FREQUENCIES:
        raw = chain(b, ident_plus(q, t), a, ident_plus(p, t))
        current = multiply(raw, inverse)
        if t == 1 and (current != IDENTITY or multiply(inverse, raw) != IDENTITY):
            raise ArithmeticError("inverse")
        modes.append([rank(subtract(raw, correct)), rank(subtract(current, IDENTITY))])
        blocks.append(current)
    # Independent cyclic convolution and reconstruction of its characters.
    op = chain(lift(b), cyclic(q), lift(a), cyclic(p), lift(inverse))
    for j in range(N):
        for k, t in enumerate(FREQUENCIES):
            out = {}
            for v, x in op[j * 3].items():
                add(out, v // 3, x * pow(t, v % 3, 7))
            if out != blocks[k][j]:
                raise ArithmeticError("direct character")
        for z in (1, 2):
            if {3 * (v // 3) + (v + z) % 3: x for v, x in op[3 * j].items()} != op[3 * j + z]:
                raise ArithmeticError("translation")
    prefix = stack(p, multiply(q, a))
    plain = 9 * modes[0][0]
    shifted, corrected = [3 * sum(v[d] for v in modes) for d in (0, 1)]
    if max(plain, shifted, corrected) > 9 * prefix:
        raise ArithmeticError("prefix bound")
    ranks = {(): 0}

    def bill(w):
        result = 0
        for r, s in product(range(3), repeat=2):
            key = schedule(w, r, s)
            if key not in ranks:
                z = chain(*(blocks[k] for k in key[::-1]))
                ranks[key] = rank(subtract(z, IDENTITY))
            result += ranks[key]
        return result

    swap = bill(SWAP)
    actual = shear(SWAP, op)
    if actual != swap:
        raise ArithmeticError("swap")
    v = chain(ai, q, a)
    annihilate = not any(multiply(v, p)) and not any(multiply(p, v))
    if annihilate:
        independent = rank(p) + rank(v)
        projector = []
        for x, y in zip(p, v):
            total = x.copy()
            for j, u in y.items():
                add(total, j, u)
            projector.append(total)
        if multiply(projector, projector) != projector or rank(projector) != independent:
            raise ArithmeticError("sum projector")
        for t, block in zip(FREQUENCIES, blocks):
            # Common auxiliary basis at the final signed permutation.
            if chain(correct, ident_plus(projector, 4 * (t - 1)), ai, bi) != block:
                raise ArithmeticError("simultaneous factors")
    report = dict(
        annihilate=annihilate,
        raw=stack(p, q),
        prefix=prefix,
        individual=rank(p) + rank(q),
        modes=modes,
        products=[plain, shifted, corrected],
        swap=swap,
        entries=sum(map(len, op)),
    )
    return report, bill, op


def compare(first, second):
    a, f, x = first
    b, g, y = second
    opposite = None
    steps = []
    for n in (1, 2, 3):
        records = []
        for w in product(ALPHABET, repeat=n):
            left, right = f(w), g(w)
            records.append([left, right])
            if left != right and opposite is None:
                if [shear(w, x), shear(w, y)] != [left, right]:
                    raise ArithmeticError("separation")
                opposite = [w, left, right]
        steps.append(records)
    simultaneous = a["annihilate"] and b["annihilate"] and a["individual"] == b["individual"]
    if (simultaneous or x == y) != (opposite is None):
        raise ArithmeticError("all-word comparison")
    return dict(
        same_modes=a["modes"] == b["modes"],
        equal=x == y,
        simultaneous=simultaneous,
        first=opposite,
        table=steps,
    )


def run(times, inputs):
    started = perf_counter()
    maps = json.loads((ARCHIVE / "paths.json").read_text())["geometry"]["maps"]
    maps = [[tuple(w) for w in op] for op in maps]
    verify_maps(maps)
    r, s, t, z = map(matrix, maps)
    prior = json.loads((inputs / "paths.json").read_text())["paths"]
    active = [(i, mark) for i, mark, _, _ in prior[0][1][0]["escaping"]]
    if any([(i, mark) for i, mark, _, _ in record[0]["escaping"]] != active for n, record in prior):
        raise ArithmeticError("attachments")
    results = []
    for names in ((0,), (13,), (14,), (13, 14)):
        words = [(1, 442, 445)] if names == (0,) else [m[0] for i, m in active if i in names]
        for literal in (True,) if names == (0,) else (True, False):
            p = projection(words, literal)
            q = chain(r, p, r)
            h = chain(s, p, z)
            if q == h:
                raise ArithmeticError("support control")
            controls = []
            # Compare fixed numerical labels and two projections conjugated
            # by the genuine transports of an escaping column.
            for kind, left, right in (("fixed", p, p), ("first_image", q, q), ("coherent", q, h)):
                first = probe(r, s, r, z, p, left)
                second = probe(s, t, z, t, p, right)
                record = compare(first, second)
                if kind == "coherent" and not record["equal"]:
                    raise ArithmeticError("coherence")
                controls.append(dict(case=kind, a=first[0], b=second[0], **record))
            results.append(dict(names=names, literal=literal, controls=controls))
    baseline = results[0]["controls"][0]
    if [baseline[k]["swap"] for k in ("a", "b")] != [36, 38]:
        raise ArithmeticError("XXIII")
    times["search"] = perf_counter() - started
    return dict(field=7, workspace=9 * N, alphabet=ALPHABET, swap=SWAP, checks=results)
