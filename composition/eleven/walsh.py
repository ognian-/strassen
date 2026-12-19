"""One clade replacement on each half, plus movable butterfly boundaries."""

import json
from collections import Counter
from itertools import product
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign7 import ARCHIVE
from ..seven.trees import Program, core
from ..ten import walsh as x

w = x.w


def configurations():
    # Independently xor each half by a fixed offset. This permutes the
    # Walsh characters up to sign. Keep both setup centres pointwise fixed.
    for roots in ((0,), (0, 85)):
        classes = {}
        for tree in product(*(x.changes(t) for t in w.T)):
            clades = tuple(sorted(w.p.clades(tree)))
            images = []
            for a, b in product(range(8), repeat=2):
                if len(roots) == 2 and a % 2:
                    continue
                perm = [j ^ (a if j < 8 else b) for j in range(16)]

                def move(s):
                    return sum(1 << perm[i] for i in range(16) if s >> i & 1)

                if sorted(w.normalize(16, move(s)) for s in w.CODE) != w.CODE:
                    raise ArithmeticError("Walsh permutation")
                images.append(tuple(sorted(map(move, clades))))
            classes.setdefault(min(images), []).append(tree)
        for group in classes.values():
            t = group[0]
            setup, moves = x.describe(t, roots)
            yield (t, roots, setup, moves), len(group)


def run(times, inputs):
    results = []
    with TemporaryDirectory() as d:
        graph = w.build(d, "cross")
        tours, cuts = (x.build(d, stem) for stem in ("tours", "cuts"))
        for j, (cfg, size) in enumerate(configurations()):
            start = perf_counter()
            r = x.experiment(graph, tours, *cfg)
            tree, roots, setup, moves = cfg
            need = 56 - setup
            pending = r["pending"]
            proofs = {}
            for rounds in (8, 0):
                rows = [(roots[-1], len(moves), len(pending), need, rounds), *moves]
                for z in pending:
                    rows.append([z ^ v for v in w.CODE] + ([] if rounds else [proofs[z][1]]))
                data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
                output = check_output([cuts], input=data, text=True)
                for z, row in zip(pending, output.splitlines(), strict=True):
                    value, key = map(int, row.split())
                    if proofs.setdefault(z, (value, key)) != (value, key):
                        raise ArithmeticError("cut replay")
                pending = [z for z in pending if proofs[z][0] >= need]
            r.update(
                orbit=size,
                cuts=proofs,
                audited=len(pending),
                open=[z for z in r["pending"] if proofs[z][0] < need],
            )
            results.append(r)
            times[j] = perf_counter() - start
    return results


def boundaries(p):
    """Enumerate predecessor-closed sets of gates still in the input basis."""
    deps = [sum(1 << (abs(j) - 1) for j in (a, b) if j) for a, b, _ in p.ops]
    required = sum(1 << (abs(r) - 1) for r in p.outputs)

    def visit(i, early, crossing):
        if i == len(deps):
            yield early, crossing | (required & early)
            return
        if not deps[i] & ~early:
            yield from visit(i + 1, early | (1 << (8 + i)), crossing)
        yield from visit(i + 1, early, crossing | (deps[i] & early))

    yield from visit(0, 255, 0)


def compose(p, early):
    """Convert both copies of a wire together, once for all consumers."""
    q = Program(16)
    wires = [(i + 1, i + 9) for i in range(8)]
    merged = {}

    def fetch(ref, before):
        i = abs(ref) - 1
        pair = wires[i]
        if not before and early >> i & 1:
            if i not in merged:
                a, b = pair
                merged[i] = q.add(a, b), q.add(a, -b)
            pair = merged[i]
        return pair if ref > 0 else tuple(-v for v in pair)

    for i, (a, b, k) in enumerate(p.ops, 8):
        before = early >> i & 1
        v = fetch(a, before)
        wires.append(
            tuple(q.scale(x, k) for x in v)
            if k
            else tuple(q.add(x, y) for x, y in zip(v, fetch(b, before)))
        )
    pairs = [fetch(x, False) for x in p.outputs]
    q.outputs = [q.scale(x, 1) for group in zip(*pairs) for x in group]
    q.check()
    q.ledger()
    return dict(ops=q.ops, outputs=q.outputs, converted=sorted(merged), core=len(q.ops) - 16)


def sharing(times, inputs):
    results = []
    for i, group in enumerate(json.loads((ARCHIVE / "trees.json").read_text())):
        start = perf_counter()
        for j, s in enumerate(group["schedules"]):
            p = Program(8)
            p.outputs = core(p, group["shape"], range(1, 9), s["order"], s["center"], s["moves"])
            counts = Counter()
            win = None
            for early, crossing in boundaries(p):
                size = crossing.bit_count()
                if size < 8:
                    raise ArithmeticError("rank")
                counts[size] += 1
                mixed = (crossing & 255) and (crossing >> 8)
                key = (
                    size,
                    not mixed,
                    -min(early.bit_count() - 8, 8 + len(p.ops) - early.bit_count()),
                )
                if win is None or key < win[0]:
                    win = key, early, crossing
            _, early, crossing = win
            plan = compose(p, early)
            if sum(1 << v for v in plan["converted"]) != crossing:
                raise ArithmeticError("boundary")
            results.append(
                dict(
                    shape=i,
                    schedule=j,
                    counts=counts,
                    early=early,
                    best=plan["core"],
                    converted=plan["converted"],
                    circuit=plan if group["minimum"] == 12 else None,
                )
            )
        times[i] = perf_counter() - start
    return results
