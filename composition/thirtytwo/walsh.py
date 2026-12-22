"""All mixed prefixes modulo a common, deadline-free continuation."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..thirtyone.walsh import w
from .common import prev


def solve(record, panel, joint, exe, audit=None):
    root, _, _, t, _, last = record["mixed"]
    assert joint["names"] == [t, t + 1, last]
    early = list(map(min, zip(*joint["times"])))
    q = w.x.Program(16)
    q.ops = record["ops"][: last - 16]
    q.outputs = list(range(1, last + 1))
    cols = list(zip(*(q.execute([int(i == j) for i in range(16)]) for j in range(16))))
    raw = " ".join(map(str, [root, *[x for h in cols for x in h]]))
    rows = check_output([exe], input=raw, text=True).splitlines()
    assert len(rows) == panel["raw"]
    # All tail reads and outputs are fixed. Every mixed prefix reaching
    # the cut leaves exactly these values, regardless of earlier order.
    head = record["ops"][: root - 17]
    tail = record["ops"][last - 16 :]
    final = {abs(j) for a, b, k in tail for j in (a, b) if 0 < abs(j) <= last}
    final.update(abs(j) for j in record["outputs"] if abs(j) <= last)
    fixed = sum(1 << j for j in final)
    groups = {}
    for line in rows:
        a = iter(map(int, line.split()))
        key = [(i, j, 0) for i, j in zip(a, a)]
        deps = tuple((1 << abs(x)) | (1 << abs(y)) for x, y, _ in head + key)
        if (fixed | union(deps)) != ((1 << (last + 1)) - 2):
            continue
        if getattr(audit, "signed", False):
            groups.setdefault(deps, []).append(key)
        else:
            groups.setdefault(deps, [key, 0])[1] += 1
    if getattr(audit, "signed", False):
        assert sum(map(len, groups.values())) == panel["live"]
    else:
        assert sum(n for k, n in groups.values()) == panel["live"]
    if audit:
        return audit(record, panel, groups, early)
    prices = Counter()
    examples = {}
    order_count = 0
    for deps, (key, n) in groups.items():
        # A prefix state is its completed set. Count all paths by ranks
        # of the three named wires. Leave tied histories distinct.
        from functools import cache

        @cache
        def routes(rem):
            if not rem:
                return {(): (1, ())}
            out = {}
            for i, v in enumerate(deps, 17):
                bit = 1 << i
                if not rem & bit or v & rem:
                    continue
                q = rem ^ bit
                after = (
                    fixed | union(a for j, a in enumerate(deps, 17) if q >> j & 1)
                ) & ~q
                if after.bit_count() > 21:
                    continue
                for stamp, (k, order) in routes(q).items():
                    r = stamp if i < t else ((i, last - 16 - q.bit_count()),) + stamp
                    old, seq = out.get(r, (0, (i,) + order))
                    out[r] = (old + k, seq)
            return out

        res = routes((1 << (last + 1)) - (1 << 17))
        assert res
        for stamp, (k, order) in res.items():
            r = tuple(v for _, v in sorted(stamp))
            prices[r] += k * n
            examples.setdefault(r, (key, order))
            order_count += k * n
        routes.cache_clear()
    suffix = panel["orders"][0][last - 16 :]
    proofs = []
    for r, (key, order) in sorted(examples.items()):
        z = w.x.Program(16)
        z.ops = head + key + tail
        z.outputs = record["outputs"]
        ledger = z.ledger()
        z.check()
        data = dict(record, ops=z.ops, ledger=ledger)
        bills = [w.charge.old.prev.program(data, k, False) for k in (0, 8)]
        full = [*order, *suffix]
        uses = Counter(abs(j) for a, b, _ in z.ops for j in (a, b) if j)
        uses.update(map(abs, z.outputs))
        bank = set(range(1, 17))
        trace = []
        for i in full:
            assert i not in bank
            for v in map(abs, z.ops[i - 17][:2]):
                if v:
                    assert v in bank
                    uses[v] -= 1
                    if not uses[v]:
                        bank.remove(v)
            bank.add(i)
            trace.append(len(bank))
        assert bank == set(map(abs, z.outputs)) and max(trace) == 21
        proofs.append(
            [r, prices[r], key, order, bills, max(trace[: last - 16]), max(trace) + 1]
        )
    # An optimum-21 whole program with a sub-21 prefix proves the
    # lower bound on the common suffix alone.
    _, _, key, _, _, peak, _ = min(proofs, key=lambda r: r[5])
    assert peak < 21
    data = dict(record, ops=head + key + tail)
    assert w.charge.schedule("shared", data, True)["price"] == 21
    assert all(tuple(x) in prices for x in joint["times"])
    return dict(
        first=early,
        orders=order_count,
        graphs=len(groups),
        suffix=suffix,
        rows=proofs,
        slack=min(max(x - y for x, y in zip(r, early)) for r in prices),
    )


def union(seq):
    z = 0
    for i in seq:
        z |= i
    return z


def run(times, inputs, audit=None):
    panel = prev("walsh")
    joint = prev("joint")["walsh"]
    with TemporaryDirectory() as d:
        exe = Path(d) / "menu"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).parents[1] / "thirtyone/mixed.cpp",
                "-o",
                exe,
            ]
        )
        return [
            solve(x, panel[j], joint[j], exe, audit)
            for j, x in enumerate(w.examples())
            if j in (1, 3)
        ]
