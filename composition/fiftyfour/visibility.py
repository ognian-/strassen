"""Fixed physical order versus first visible trade and actual recoding."""

from collections import Counter
from hashlib import sha256
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from . import _sender as se


def ternary(words, mask):
    return [
        sum((w // 3**i % 3) << (2 * i) for i in range(7) if mask >> i & 1)
        for w in words
    ]


def pool():
    data = {}
    graphs = {}
    for s in se.schedules():
        if s == se.PILOT:
            continue
        w, g = se.graph(s)
        ids = {}
        for mask in sorted(range(128), key=lambda i: (i.bit_count(), i)):
            a = se.contract(g, ternary(w, mask))
            if a is not None:
                ids[mask] = graphs.setdefault(a, len(graphs))
        full = se.contract(g, se.MESSAGES)
        assert ids[127] == graphs[full]
        data[s] = ids
    return graphs, data


def solve(graphs, times):
    with TemporaryDirectory() as d:
        path = Path(d) / "fixed"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-DLIV_FIXED",
                Path(__file__).with_name("prefixes.cpp"),
                "-o",
                path,
            ]
        )
        inp = se.native_input(graphs)
        start = perf_counter()
        raw = check_output([path], input=inp)
        times["fixed"] = perf_counter() - start
    return raw


def decode(graphs, txt):
    seq = iter(txt.decode().splitlines())
    rows = []
    total = 0
    for g in graphs:
        flag, _, *counts = next(seq).split()
        assert flag == "G"
        total += sum(map(int, counts))
        bills = []
        for j in range(31):
            val, *q = map(int, next(seq).split())
            groups = tuple(zip(q[::2], q[1::2], strict=True))
            code = se.expand_code(groups)
            lengths = [len(code[k]) for k in se.MESSAGES]
            assert val == 2 * sum(lengths) + (
                (1 if j < 15 else -1)
                * sum(x * y for x, y in zip(se.TRADES[j % 16], lengths, strict=True))
                if j != 15
                else 0
            )
            for i, (nbr, mask) in enumerate(g):
                colors = {code[m] for k, m in enumerate(se.MESSAGES) if mask >> k & 1}
                assert len(colors) == 1
                assert all(
                    not nbr >> a & 1
                    or code[se.MESSAGES[(b & -b).bit_length() - 1]] not in colors
                    for a, (_, b) in enumerate(g)
                )
            bills.append((val, groups))
        rows.append(bills)
    assert next(seq, None) is None
    return rows, total


def first(s, p, pairs):
    pos = [sum(1 << k for k, c in enumerate(s[::-1]) if int(c) == j) for j in range(6)]
    degree = 0
    for a, b in pairs:
        d = abs(pos[a] - pos[b])
        if not d:
            return -1
        q = 1
        while d % p == 0:
            q *= p
            d //= p
        degree += q
    return degree


def pascal(p):
    z = np.zeros((2048, 2048), dtype=np.int16)
    z[:, 0] = 1
    for i in range(1, len(z)):
        z[i, 1 : i + 1] = (z[i - 1, :i] + z[i - 1, 1 : i + 1]) % p
    return z


def shifts(keys, primes):
    counts = Counter()
    firsts = {}
    change = Counter()
    for s in keys:
        for i in [-1, *range(11)]:
            v = s if i == -1 else s[:i] + s[i + 1 :]
            w = [int("".join(str(m >> int(c) & 1) for c in v), 2) for m in se.MESSAGES]
            for p, pas in primes.items():
                # Actual sums, one row per trade. At most eight nonzero entries.
                q = np.array(se.TRADES, dtype=np.int16) @ pas[w, : 1 << len(v)] % p
                for j, pairs in enumerate(se.PAIRS):
                    d = first(v, p, pairs)
                    y = q[j]
                    x = np.flatnonzero(y)
                    assert d == (int(x[0]) if len(x) else -1)
                    if i == -1:
                        assert d >= 3
                        value = (
                            sum(
                                z * comb(a, d)
                                for z, a in zip(se.TRADES[j], w, strict=True)
                            )
                            % p
                        )
                        assert value == int(y[d]) and value
                        firsts[s, j, p] = d
                        counts[p, d] += 1
                    else:
                        old = firsts[s, j, p]
                        status = (
                            "lost"
                            if d < 0
                            else "down"
                            if d < old
                            else "same"
                            if d == old
                            else "up"
                        )
                        change[p, status] += 1
    return counts, firsts, change


def sample(s, j, mask, incoming):
    w, g = se.graph(s)
    groups = incoming[1]
    code = se.expand_code(groups)
    _, rows, _ = se.channel(s)
    assert all(len({code[m] for m in r}) == len(r) for r in rows.values())
    opposite = {63 - m: p for m, p in code.items()}
    assert all(len({opposite[m] for m in r}) == len(r) for r in rows.values())
    # Complement is a signed reflection for every single ternary digit
    # only in special cases. Use this row for the full-code sign control.
    readings = ternary(w, mask)
    assert se.contract(g, readings)
    assert len(
        {(a, code[m]) for a, m in zip(readings, se.MESSAGES, strict=True)}
    ) == len(set(readings))
    return [s, j, mask, incoming[0], [code[m] for m in se.MESSAGES]]


def run(times, inputs):
    graphs, data = pool()
    raw = solve(graphs, times)
    rows, total = decode(graphs, raw)
    primes = {p: pascal(p) for p in (2, 3, 5)}
    counts, order, change = shifts(data, primes)
    hist = Counter()
    toll = Counter()
    keep = []
    signs = Counter()
    examples = {}
    for s, ids in data.items():
        w, g = se.graph(s)
        full = rows[ids[127]]
        for j in range(15):
            optimum = full[j][0]
            uniform = full[15][0]
            assert optimum <= uniform and full[j + 16][0] == optimum
            sign = optimum < uniform
            d = order[s, j, 3]
            v = [int(x) for x in primes[3][list(w), d]]
            q = se.contract(g, v)
            firstbill = None
            if q:
                assert len(q) == 3
                masses = [
                    sum(2 + se.TRADES[j][i] for i in range(20) if group >> i & 1)
                    for _, group in q
                ]
                firstbill = 80 - max(masses)
                assert firstbill >= optimum
            useful = next(mask for mask in ids if rows[ids[mask]][j][0] == optimum)
            neg = next(mask for mask in ids if rows[ids[mask]][j + 16][0] == optimum)
            both = next(
                mask
                for mask in ids
                if all(rows[ids[mask]][u][0] == optimum for u in (j, j + 16))
            )
            signs[useful.bit_count(), neg.bit_count(), both.bit_count()] += 1
            if q:
                second = 80 - max(
                    4 * group.bit_count() - cost
                    for cost, (_, group) in zip(masses, q, strict=True)
                )
                assert second >= optimum
            else:
                second = None
            leg = next(iter(ids))
            toll[leg.bit_count(), useful.bit_count()] += 1
            status = "reaches" if firstbill == optimum else "loses" if q else "loop"
            hist[d, sign, status] += 1
            key = f"{int(sign)}_{status}_{useful.bit_count()}"
            if key not in examples:
                examples[key] = sample(s, j, useful, rows[ids[useful]][j]) + [
                    d,
                    firstbill,
                    uniform,
                    leg,
                ]
            keep.append(
                [
                    s,
                    j,
                    d,
                    sign,
                    firstbill,
                    uniform,
                    optimum,
                    leg,
                    useful,
                    second,
                    neg,
                    both,
                ]
            )
    return {
        "nonpilot": len(data),
        "graphs": len(graphs),
        "census": total,
        "native": sha256(raw).hexdigest(),
        "signed_orbit": se.PAIRS,
        "degrees": [[*k, c] for k, c in sorted(counts.items())],
        "deletion": [[*k, c] for k, c in sorted(change.items())],
        "prediction": [[*k, c] for k, c in sorted(hist.items())],
        "joint": [[*k, c] for k, c in sorted(signs.items())],
        "prices": [[*k, c] for k, c in sorted(toll.items())],
        "samples": examples,
        "fixed": keep,
    }
