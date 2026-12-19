"""Price joint transposed output synthesis, preserving every multi-hit dot choice."""

import json
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from itertools import product
from ..campaign16 import ARCHIVE
from ..sixteen import compiler as a
from ..sixteen.hybrid import prepare, output, execute
from ..fifteen.compiler import sign, orient, embed, indices, support, compact


def targets(host, core, special, lib):
    # Use one slot per oriented product, even across core and dot.
    mask = core | sum(1 << j for j, b in special)
    slots = {}
    for u, v, w in host:
        if any(w[k] for k in indices(core)):
            key = orient(u), orient(v)
            slots[key] = [w[k] * sign(u) * sign(v) if core >> k & 1 else 0 for k in range(9)]
    for i, b in special:
        for u, v in lib[b]:
            x, y = embed(u, 0, i // 3), embed(v, 1, i % 3)
            row = slots.setdefault((orient(x), orient(y)), [0] * 9)
            row[i] += sign(x) * sign(y)
    return slots, tuple(tuple(w[j] for j in indices(mask)) for w in slots.values())


def program(host, mask, core, path, lib, synth=output, prepare=prepare):
    # Synthesize the complete transposed stage, including private dots.
    dots = dict(path)
    choices = [(j, dots.get(j, -1)) for j in indices(mask ^ core)]
    standard = [(v[:3], v[:3]) for v in a.UNIT[:3]]
    slots, rows = targets(host, core, choices, lib + [standard])
    ops = []

    def emit(op, u, v):
        ops.append((op, u, v))
        return 18 + len(ops)

    def stage(p, src):
        env = [0, *src]

        def get(j):
            return env[abs(j)] * (1 if j > 0 else -1)

        for i, j in p["gates"]:
            env.append(emit("+", get(i), get(j)))
        return [get(j) for j in p["outputs"]]

    inputs = []
    for axis in (0, 1):
        need = tuple(sorted({key[axis] for key in slots} - set(a.UNIT)))
        units = list(range(1 + axis * 9, 10 + axis * 9))
        inputs.append(
            dict(zip(a.UNIT + need, units + stage(prepare(axis, need), units), strict=True))
        )
    products = [emit("*", inputs[0][u], inputs[1][v]) for u, v in slots]
    outputs = stage(synth(rows), products)
    record = dict(
        mask=mask,
        core=core,
        path=path,
        ops=ops,
        outputs=outputs,
        adds=len(ops) - len(products),
        products=len(products),
    )
    live = set(map(abs, outputs))
    for j, (_, u, v) in reversed(list(enumerate(ops, 19))):
        if j not in live:
            raise ArithmeticError("dead gate")
        live.update([abs(u), abs(v)])
    for i, j in product(range(9), repeat=2):
        truth = [int(i % 3 == j // 3 and i // 3 * 3 + j % 3 == k) for k in indices(mask)]
        if execute(record, a.UNIT[i], a.UNIT[j]) != truth:
            raise ArithmeticError("units")
    return record


def run(times, inputs, synth=output, prepare=prepare):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    old = panel["curves"]
    hosts, _ = a.library()
    lib = list(a.bases())

    @lru_cache(None)
    def limit(mask, p):
        lines = old[mask - 1]
        if p < min(r[0] for r in lines):
            return float("inf")
        return max(add + (q - p) * Fraction(lo) for q, add, lo, *_ in lines).__ceil__()

    menus = []
    for i in range(9):
        choices = []
        for j, dot in enumerate(lib):
            keys = frozenset((embed(u, 0, i // 3), embed(orient(v), 1, i % 3)) for u, v in dot)
            need = frozenset((axis, w) for k in keys for axis, w in enumerate(k) if w not in a.UNIT)
            choices.append((j, keys, need))
        menus.append(choices)
    counts = Counter()
    ledger = [{p: [add, *row] for p, add, lo, hi, *row in lines} for lines in old]
    witnesses = {}
    changed = []
    for h, host in enumerate(hosts):
        active = support(host)
        keys = [(orient(u), orient(v)) for u, v, w in host]
        # At most one basis per dot can hit twice on this library.
        many = {}
        for i, choices in enumerate(menus):
            for j, s, req in choices:
                if len(s.intersection(keys)) >= 2:
                    if i in many:
                        raise ArithmeticError("multiple bases")
                    many[i] = j, s, req
        for core in range(1, 512):
            used = frozenset(k for k, u in zip(keys, active) if core & u)
            possible = [
                i for i, (_, s, _) in many.items() if not core >> i & 1 and len(s & used) >= 2
            ]
            if not possible:
                continue
            base = {(axis, w) for k in used for axis, w in enumerate(k) if w not in a.UNIT}
            letters = {}

            def encode(req):
                return sum(1 << letters.setdefault(v, len(letters)) for v in sorted(req - base))

            ordinary = {}
            for i in indices(511 ^ core):
                opts = {0: (0, ())}
                for j, s, req in menus[i]:
                    if len(s & used) == 1:
                        opts[encode(req)] = (1, ((i, j),))
                ordinary[i] = compact(opts)
            for pick in range(1, 1 << len(possible)):
                forced = [possible[i] for i in indices(pick)]
                sub = core | sum(1 << i for i in forced)
                path = tuple((i, many[i][0]) for i in forced)
                saved = sum(len(many[i][1] & used) for i in forced)
                extra = encode(set().union(*(many[i][2] for i in forced)))
                _, rows = targets(host, core, path, lib)
                lower = (
                    len({orient(w) for w in rows if sum(map(abs, w)) > 1})
                    + len(rows)
                    - sub.bit_count()
                )
                counts["patterns"] += 1
                work = {sub: {extra: (saved, path)}}
                for i in indices(511 ^ sub):
                    for m, choices in list(work.items()):
                        opts = {}
                        for u, (n, p) in choices.items():
                            for v, (r, t) in ordinary[i].items():
                                if n + r > opts.get(u | v, (-1,))[0]:
                                    opts[u | v] = (n + r, p + t)
                        work[m | 1 << i] = compact(opts)
                names = list(letters)
                stage = None
                for m, choices in work.items():
                    dots = (m ^ core).bit_count()
                    for extras, (hits, how) in choices.items():
                        counts["plans"] += 1
                        p = len(used) + 3 * dots - hits
                        threshold = limit(m, p)
                        fixed = len(base) + extras.bit_count() + 2 * (dots - len(path))
                        if fixed + lower >= threshold:
                            continue
                        if stage is None:
                            stage = len(synth(rows)["gates"])
                            counts["outputs"] += 1
                            _, core_rows = targets(host, core, [], lib)
                            gain = len(synth(core_rows)["gates"]) + 2 * len(path) - stage
                            if gain:
                                changed.append([h, core, path, gain])
                        if fixed + stage >= threshold:
                            continue
                        counts["inputs"] += 1
                        demand = base | {names[i] for i in indices(extras)}
                        add = (
                            stage
                            + 2 * (dots - len(path))
                            + sum(
                                prepare(t, tuple(sorted(v for i, v in demand if i == t)))["cost"]
                                for t in range(2)
                            )
                        )
                        if add < threshold and (
                            p not in ledger[m - 1] or add < ledger[m - 1][p][0]
                        ):
                            ledger[m - 1][p] = [add, h, core, how, hits, True]
    curves = [list(a.envelope(d)) for d in ledger]
    for m, (before, after) in enumerate(zip(old, curves), 1):
        if [r[:4] for r in after] != [r[:4] for r in before]:
            counts["wins"] += 1
        for p, add, _, _, h, core, path, saved, *rest in after:
            if saved:
                r = program(hosts[h], m, core, path, lib, synth, prepare)
                if (r["products"], r["adds"]) != (p, add):
                    raise ArithmeticError("joint price")
                witnesses[m, p] = dict(host=h, **r)
    h, core, path, gain = max(changed, key=lambda t: t[-1])
    mask = core | sum(1 << j for j, _ in path)
    example = dict(host=h, gain=gain, **program(hosts[h], mask, core, path, lib, synth, prepare))
    return dict(
        counts=counts,
        example=example,
        changes=changed,
        curves=curves,
        programs=list(witnesses.values()),
    )
