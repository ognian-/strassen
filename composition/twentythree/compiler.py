"""Cross two rows and columns in four new dots, retaining a private core output."""

import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product

from ..campaign19 import ARCHIVE
from ..nineteen.compiler import output
from ..twentytwo.compiler import library, live, p

UNIT = p.a.UNIT


def blocks():
    # A two by two rank-seven block. The third inner coordinate remains private.
    # Rows of the left, right and output factors are in row-major order.
    terms = [
        ((1, 0, 0, 1), (1, 0, 0, 1), (1, 0, 0, 1)),
        ((0, 0, 1, 1), (1, 0, 0, 0), (0, 0, 1, -1)),
        ((1, 0, 0, 0), (0, 1, 0, -1), (0, 1, 0, 1)),
        ((0, 0, 0, 1), (-1, 0, 1, 0), (1, 0, 1, 0)),
        ((1, 1, 0, 0), (0, 0, 0, 1), (-1, 1, 0, 0)),
        ((-1, 0, 1, 0), (1, 1, 0, 0), (0, 0, 0, 1)),
        ((0, 1, 0, -1), (0, 0, 1, 1), (1, 0, 0, 0)),
    ]
    for rs, cs, ks in product(list(combinations(range(3), 2)), repeat=3):
        other = 3 - sum(ks)
        mask = sum(1 << (3 * i + j) for i in rs for j in cs)
        for a, b, c in product([1, -1], repeat=3):

            def embed(v, r, s, h, k):
                row = [0] * 9
                for l, x in enumerate(v):
                    row[3 * r[l // 2] + s[l % 2]] = (
                        x * (h if l // 2 else 1) * (k if l % 2 else 1)
                    )
                return tuple(row)

            add = [
                (embed(u, rs, ks, a, c), embed(v, ks, cs, c, b), embed(w, rs, cs, a, b))
                for u, v, w in terms
            ]
            for i, j in product(rs, cs):
                add.append((UNIT[3 * i + other], UNIT[3 * other + j], UNIT[3 * i + j]))
            assert sum(sum(map(abs, w)) > 1 for _, _, w in add) == 5
            yield mask, add


def standard(mask):
    return [
        (UNIT[i // 3 * 3 + k], UNIT[3 * k + i % 3], UNIT[i])
        for i in p.indices(mask)
        for k in range(3)
    ]


def combine(core, terms):
    slots = {k: v.copy() for k, v in core.items()}
    for u, v, w in terms:
        a = slots.setdefault((p.orient(u), p.orient(v)), [0] * 9)
        for i, x in enumerate(w):
            a[i] += x * p.sign(u) * p.sign(v)
    return slots


@cache
def stage(forms):
    # Each nonunit in the finite library has exactly two letters.
    tab = {x: j for j, x in enumerate(UNIT, 1)}
    gates = []
    for v in forms:
        if v in tab:
            continue
        row = [(i + 1) * x for i, x in enumerate(v) if x]
        while len(row) > 1:
            a, b = row.pop(), row.pop()
            gates.append([a, b])
            row.append(9 + len(gates))
        tab[v] = row[0]
    return gates, tab


def compile_slots(slots, mask):
    ops = []

    def emit(op, u, v):
        ops.append([op, u, v])
        return len(ops) + 18

    inputs = []
    form_count = 0
    for i in (0, 1):
        forms = tuple(sorted({k[i] for k in slots} - set(UNIT)))
        form_count += len(forms)
        gates, ids = stage(forms)
        env = [0, *range(1 + i * 9, 10 + i * 9)]

        def ref(v):
            return env[abs(v)] * (1 if v > 0 else -1)

        for a, b in gates:
            env.append(emit("+", ref(a), ref(b)))
        inputs.append({v: ref(k) for v, k in ids.items()})
    rows = tuple(tuple(w[j] for j in p.indices(mask)) for w in slots.values())
    rev = output(rows)
    lower = (
        form_count
        + len({p.orient(w) for w in rows if sum(map(abs, w)) > 1})
        + len(rows)
        - mask.bit_count()
    )
    after = [0] + [emit("*", inputs[0][u], inputs[1][v]) for u, v in slots]

    def get(v):
        return after[abs(v)] * (1 if v > 0 else -1)

    for a, b in rev["gates"]:
        after.append(emit("+", get(a), get(b)))
    z = dict(
        mask=mask,
        ops=ops,
        outputs=list(map(get, rev["outputs"])),
        products=len(slots),
        adds=len(ops) - len(slots),
        lower=lower,
    )
    assert z["adds"] >= lower
    z["peak"] = live(z)
    return z


def verify(r):
    # All coefficients at once, with disjoint label ranges for inputs and products.
    values = [{}] + [{i: 1} for i in range(18)]

    def read(v):
        return {k: x * (1 if v > 0 else -1) for k, x in values[abs(v)].items()}

    for op, u, v in r["ops"]:
        a, b = read(u), read(v)
        if op == "*":
            assert max(a) < 9 <= min(b) and max(b) < 18
            a = {18 + 9 * i + j - 9: x * y for i, x in a.items() for j, y in b.items()}
        else:
            for j, x in b.items():
                a[j] = a.get(j, 0) + x
        values.append({i: x for i, x in a.items() if x})
    for i, v in zip(p.indices(r["mask"]), r["outputs"], strict=True):
        assert read(v) == {
            18 + 9 * (3 * (i // 3) + j) + 3 * j + i % 3: 1 for j in range(3)
        }


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    base = {}
    for h, host in enumerate(hosts):
        for i in range(9):
            base[h, i] = p.targets(host, 1 << i, [], [])[0]
    stats = Counter()
    examples = {}
    log = {}
    best = {}
    blocks0 = list(blocks())

    @cache
    def limit(mask, n):
        r = panel["curves"][mask - 1]
        if n < min(v[0] for v in r):
            return 10**6
        return max(a + Fraction(lo) * (q - n) for q, a, lo, *_ in r)

    for b, (m, terms) in enumerate(blocks0):
        for h, i in [
            (-1, -1),
            *[(h, i) for i in p.indices(511 ^ m) for h in range(len(hosts))],
        ]:
            core = {} if h < 0 else base[h, i]
            mask = m if h < 0 else m | 1 << i
            if (h, i, m) not in log:
                q = compile_slots(combine(core, standard(m)), mask)
                verify(q)
                log[h, i, m] = q
            old = log[h, i, m]
            r = compile_slots(combine(core, terms), mask)
            verify(r)
            n, a = r["products"], r["adds"]
            t = (n - old["products"], a - old["adds"], r["lower"] - a)
            stats[t] += 1
            witness = dict(host=h, extra=i, block=b)
            if t not in examples:
                examples[t] = dict(**witness, program=r, control=old)
            key = mask, n
            if key not in best or a < best[key]["program"]["adds"]:
                best[key] = dict(**witness, program=r)
    records = []
    for (m, n), z in sorted(best.items()):
        lim = limit(m, n)
        records.append(
            dict(
                **z,
                threshold=str(lim) if lim < 10**6 else None,
                strict=z["program"]["adds"] < lim,
            )
        )
    return dict(
        blocks=len(blocks0),
        control=len(log),
        total=sum(stats.values()),
        stats=sorted(stats.items()),
        examples=list(examples.values()),
        front=records,
    )
