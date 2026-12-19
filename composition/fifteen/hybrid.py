"""Emit executable hybrid plans with shared signed linear and product wires."""

import json

from .compiler import embed, indices, library, orient, sign, x


def build(host, mask, plan, lib):
    products, adds, lo, hi, j, core, choices, saved = plan
    active, stages = x.sliced(host, core)
    instructions = []

    def emit(op, a, b):
        instructions.append((op, a, b))
        return 18 + len(instructions)

    def stage(i, inputs):
        data = x.synthesize((i == 2, stages[i][1]))
        handles = [0, *inputs]

        def get(j):
            return handles[abs(j)] * (1 if j > 0 else -1)

        for a, b in data["gates"]:
            handles.append(emit("+", get(a), get(b)))
        return [get(j) for j in data["outputs"]]

    inputs = [stage(i, [9 * i + k + 1 for k in stages[i][0]]) for i in range(2)]
    known = {}
    shared = {}
    terms = []
    for h, left, right in zip(active, *inputs, strict=True):
        a, b, _ = host[h]
        known[0, orient(a)] = left * sign(a)
        known[1, orient(b)] = right * sign(b)
        w = emit("*", left, right)
        terms.append(w)
        shared[orient(a), orient(b)] = sign(a) * sign(b) * w
    outputs = dict(zip(stages[2][0], stage(2, terms), strict=True))

    def form(axis, v):
        k = axis, orient(v)
        if k not in known:
            letters = [a * (i + 9 * axis + 1) for i, a in enumerate(k[1]) if a]
            if len(letters) > 2:
                raise ArithmeticError("missing form")
            known[k] = letters[0] if len(letters) == 1 else emit("+", *letters)
        return sign(v) * known[k]

    dots = dict(choices)
    standard = [(v, v) for v in [[int(i == j) for i in range(3)] for j in range(3)]]
    hits = 0
    for k in indices(mask ^ core):
        values = []
        for a, b in lib[dots[k]] if k in dots else standard:
            u = embed(a, 0, k // 3)
            v = embed(b, 1, k % 3)
            key = orient(u), orient(v)
            if key in shared:
                hits += 1
                values.append(sign(u) * sign(v) * shared[key])
            else:
                values.append(emit("*", form(0, u), form(1, v)))
        outputs[k] = emit("+", emit("+", values[0], values[1]), values[2])
    if (
        hits != saved
        or len(instructions) != products + adds
        or sum(op == "*" for op, *_ in instructions) != products
    ):
        raise ArithmeticError("price")
    return dict(mask=mask, plan=plan, ops=instructions, outputs=[outputs[i] for i in indices(mask)])


def execute(record, left, right):
    if len(left) != 9 or len(right) != 9:
        raise ValueError("two flattened 3 by 3 inputs")
    values = [None, *left, *right]

    def get(i):
        return values[abs(i)] * (1 if i > 0 else -1)

    for op, a, b in record["ops"]:
        values.append(get(a) * get(b) if op == "*" else get(a) + get(b))
    return [get(i) for i in record["outputs"]]


def run(times, inputs):
    panel = json.loads((inputs / "compiler.json").read_text())
    hosts, _ = library()
    out = []
    units = [[int(i == j) for i in range(9)] for j in range(9)]
    for m, rows in enumerate(panel["curves"], 1):
        for row in rows:
            if not row[-1]:
                continue
            record = build(hosts[row[4]], m, row, panel["bases"])
            for i, a in enumerate(units):
                for j, b in enumerate(units):
                    if execute(record, a, b) != [
                        x.a.x.f.TARGET[81 * i + 9 * j + k] for k in indices(m)
                    ]:
                        raise ArithmeticError("matrix units")
            out.append(record)
    return out
