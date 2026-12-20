"""Changing an exact two-output cut for signed Walsh arrivals."""

import json
from functools import cache
from time import perf_counter

from ..twentysix import eml as prior
from .common import get


def pairs(columns, e):
    # The normalized Walsh row 0 is all ones. Either sign is permitted.
    return [
        (j, columns[e[0]][j])
        for j in range(1, 16)
        if len({columns[t][j] for t in e}) == 1
    ]


def plans(columns, e):
    # Minimize the number of blocks with a single pair per block.
    @cache
    def suffix(i):
        if i == len(e):
            return 0, 1, []
        good = []
        for h in range(i + 1, len(e) + 1):
            p = pairs(columns, e[i:h])
            if not p:
                break
            d, n, w = suffix(h)
            good.append((1 + d, n * len(p), [(i, h, *p[0]), *w]))
        k = min(r for r, n, w in good)
        return (
            k,
            sum(n for r, n, w in good if r == k),
            next(w for r, n, w in good if r == k),
        )

    return suffix(0)


def curves(code, roots, spans):
    # Register IDs 0..15 old inputs, 16..31 old outputs, 32 the unit.
    starts = [0] * 33 + [i + 1 for i in range(len(code))]
    lasts = [0] * len(starts)
    for t, (a, b) in enumerate(code, 1):
        if a < 0:
            continue
        for i in (a, b):
            assert i < t + 32
            lasts[i] = t
    # The arithmetic occurrence graph appends fresh loads at explicit IDs.
    for loc, x, y, label in spans:
        starts[loc] = x
        assert code[loc - 33] == (-1, label)
        # The symbolic load itself has no operand edges.
    for r in roots:
        lasts[r] = len(code) + 1
    add = [[] for _ in range(len(code) + 2)]
    drop = [[] for _ in add]
    for i, (a, b) in enumerate(zip(starts, lasts)):
        assert a <= b
        add[a].append(i)
        drop[b].append(i)
    live = set()
    trace = []
    for t, new in enumerate(add):
        live.update(new)
        if 1 <= t <= len(code):
            a, b = code[t - 1]
            if a >= 0:
                assert {a, b, t + 32} <= live
        owners = sum(a <= t <= b for index, a, b, k in spans)
        if not trace or len(live) + owners > trace[-1][1]:
            trace.append([t, len(live) + owners, owners, sorted(live)])
        if t == len(code) + 1:
            assert live == set(roots)
        live.difference_update(drop[t])
    return trace


def patch(X, e, j, s, store=False):
    # Validate complete linear coefficient vectors of source registers.
    width = 16 + len(e)

    def unit(i):
        return tuple(int(k == i) for k in range(width))

    inputs = list(range(16))
    outs = list(range(16, 32))
    one = 32
    value = (
        [unit(i) for i in range(16)]
        + [tuple(X[i][q] if i < 16 else 0 for i in range(width)) for q in range(16)]
        + [None]
    )
    code = []
    source = []
    spans = []

    def gate(a, b):
        v = len(value)
        assert a < v and b < v
        code.append((a, b))
        value.append(None)
        return v

    def exp(x):
        return gate(x, one)

    def H(x):
        G = gate(x, exp(x))
        return gate(one, exp(gate(one, G)))

    def signed(y, x, c, h=None):
        if h is None:
            h = H(x)
        left, right = (x, h) if c == 1 else (h, x)
        v = gate(left, exp(gate(right, exp(y))))
        value[v] = tuple(t + c * u for t, u in zip(value[y], value[x]))
        source.append((y, x, c, h, v))
        return v

    changed = list(e)
    if j:
        assert all(X[t][j] == s for t in changed)
        same = [t for t in range(16) if X[t][j] == s]
        complement = [t for t in range(16) if X[t][j] != s]
        assert len(same) == len(complement) == 8
        C = signed(outs[0], outs[j], s)
        for k in same:
            C = signed(C, inputs[k], -1)
        assert value[C] == tuple(int(t in same) for t in range(width))
        outs[0], outs[j] = C, None
    for i, k in enumerate(e):
        b = gate(-1, k)
        begin = len(code)
        value[b] = unit(16 + i)
        # Keep fresh as the reusable operand. The old value can die at X(old).
        diff = signed(inputs[k], b, -1)
        inputs[k] = b
        h = H(diff)
        for q in range(16):
            if j and q == j:
                continue
            outs[q] = signed(outs[q], diff, -X[k][q], h)
        spans.append((b, begin, len(code), k))
    if j:
        C = outs[0]
        D = inputs[complement[0]]
        for t in complement[1:]:
            D = signed(D, inputs[t], 1)
        outs[0] = signed(C, D, 1)
        outs[j] = signed(C, D, -1) if s == 1 else signed(D, C, -1)
    assert len(set(inputs + outs)) == 32
    for q, v in enumerate(outs):
        expected = [0] * width
        for t, r in enumerate(inputs):
            for index, b in enumerate(value[r]):
                expected[index] += X[t][q] * b
        assert value[v] == tuple(expected)
    trace = curves(code, inputs + outs, spans)
    G = len(code) - len(e)
    assert G == (162 if j else 0) + (74 if j else 78) * len(e)
    assert trace[-1][1] == (36 if j else 37)
    record = dict(
        source=len(source), gates=G, loads=33 + len(e), peak=trace[-1][1], owners=spans
    )
    if store:
        record.update(code=code, arithmetic=source, roots=inputs + outs, trace=trace)
    return record


def run(times, inputs):
    t = perf_counter()
    old = get("eml")
    assert json.loads(json.dumps(prior.run({}, inputs))) == old
    times["controls"] = perf_counter() - t
    start = perf_counter()
    X, raw, answers = prior.prior.old.prior.walsh_data()
    assert all(row[0] == 1 for row in X)
    assert {
        tuple(row[a] * row[b] for row in X) for a in range(16) for b in range(a + 1, 16)
    } == {tuple(row[c] for row in X) for c in range(1, 16)}
    examples = {}
    data = []

    @cache
    def block(e, p, s):
        return patch(X, e, p, s)

    for saved in old["edits"]:
        e = tuple(saved["edit"])
        n, count, plan = plans(X, e)
        control = block(e, 0, 1)
        tests = [block(e[i:k], p, s) for i, k, p, s in plan]
        assert all(q["peak"] == 36 for q in tests)
        if str(n) not in examples or e == tuple(range(8)):
            examples[str(n)] = [
                e,
                plan,
                [patch(X, e[i:k], p, s, True) for i, k, p, s in plan],
            ]
        data.append(
            dict(
                edit=e,
                single=pairs(X, e),
                count=count,
                plan=plan,
                control=control,
                phases=tests,
                bill=[sum(q[k] for q in tests) for k in ("source", "gates", "loads")],
            )
        )
    times["blocks"] = perf_counter() - start
    start = perf_counter()
    # Each segment returns all 32 values. For consecutive segments resident
    # values are carried in place. Input loads after launch are just the edits.
    from .common import XXIV

    selected = [
        next(r for r in data if list(r["edit"]) == t)
        for t in get("eml", XXIV)["chain"]["edits"]
    ]
    result = [sum(t["bill"][j] for t in selected) for j in range(2)]
    plans0 = [len(t["plan"]) for t in selected]
    times["stream"] = perf_counter() - start
    return dict(
        rows=data,
        examples=examples,
        bill=result,
        blocks=plans0,
        controls=old["policies"],
    )
