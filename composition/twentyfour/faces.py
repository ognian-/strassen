"""Marked lift repairs and common chart decisions under equal Smith data."""

import json
from collections import Counter
from itertools import chain
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from ..twelve import union as u
from ..twentythree.faces import F, N, Z
from ..twentythree.rdic import Pricing
from .rdic import optimum

ROOT = 4259927


def solutions(matrix, right, width):
    # Return all vectors, making tie recovery independent of an echelon rule.
    piv = {}
    for x, b in zip(matrix, right, strict=True):
        while x:
            t = x.bit_length() - 1
            if t not in piv:
                piv[t] = x, b
                break
            v, c = piv[t]
            x ^= v
            b ^= c
        else:
            if b:
                return []
    words = [0]
    for j in range(width):
        if j in piv:
            v, b = piv[j]
            words = [x | (((x & v).bit_count() % 2 ^ b) << j) for x in words]
        else:
            words.extend([x | 1 << j for x in words])
    value = min(map(int.bit_count, words))
    return sorted(x for x in words if x.bit_count() == value)


def dot(v, m):
    return sum(t for i, t in enumerate(v) if m >> i & 1)


def marked(fixed, keys, proof):
    index = {k: i for i, k in enumerate(keys)}
    dual = [0] * len(keys)
    for k, t in zip(proof["rows"], proof["dual"]):
        dual[index[tuple(k)]] = t
    h = proof["separating"]
    initial = [dot(v, h) for v in fixed]
    if any(v % 2 for v in initial):
        raise ArithmeticError("parity")
    binary = list(map(u.parity, fixed))
    p = solutions(binary, [(v // 2) & 1 for v in initial], 26)[0]
    lifted = [a + 2 * dot(v, p) for a, v in zip(initial, fixed)]
    if any(v % 4 for v in lifted):
        raise ArithmeticError("lifting")
    rhs = [(v // 4) & 1 for v in lifted]
    if solutions(binary, rhs, 26):
        raise ArithmeticError("obstruction")

    def check(col):
        z = [x | ((v & 1) << 26) for x, v in zip(binary, col)]
        if any((x & h).bit_count() % 2 for x in z):
            raise ArithmeticError("extension")
        dot1 = sum(x * y for x, y in zip(dual, col))
        if dot1 % 2 != 1:
            raise ArithmeticError("unit residual")
        outcomes = []
        for i in [-1, *[j for j, k in enumerate(keys) if k[1] >= 0]]:
            a = z if i < 0 else z[:i] + z[i + 1 :]
            b = rhs if i < 0 else rhs[:i] + rhs[i + 1 :]
            extra = all(not (v & (h | (1 << 26))).bit_count() % 2 for v in a)
            answers = solutions(a, b, 27)
            if not answers or any(
                any((v & x).bit_count() % 2 != t for v, t in zip(a, b)) for x in answers
            ):
                raise ArithmeticError("lift choices")
            if i < 0 and any(not x >> 26 for x in answers):
                raise ArithmeticError("missing repair")
            outcomes.append([extra, answers])
        return dot1, outcomes

    return h, p, rhs, check


def blank():
    bases = (*u.BASES, *u.EXTRA)
    common = json.loads((ARCHIVE / "faces.json").read_text())["routes"]
    loops = common["after_loops"]
    args = []
    lengths = []
    fixed = []
    labels = []
    for b in bases:
        powers = []
        t = b
        while t <= max(N, Z):
            powers.append(t)
            t *= b
        lengths.append(powers)
        args.append(str(len(powers)))
        addr = 0
        for p in powers:
            v = tuple(
                sum((1 if x > y else -1) * (abs(x - y) // p) for x, y in zip(w, w[1:]))
                for w in loops
            )
            args.append(" ".join(str(u.parity([t >> j for t in v])) for j in range(3)))
            if b in u.BASES:
                fixed.append(v)
                labels.append((b, addr if any(v) else -1))
            addr += int(any(v))
    return common, loops, bases, args, lengths, fixed, labels


def column(a, powers):
    # Both orientations of the square must restrict to precisely the
    # same integer row on the rooted fibre.
    first, second = a - N, Z - a
    other, last = ROOT - N, Z - ROOT

    def quotient(x, k):
        return (-1 if x > 0 else 1) * (abs(x) // k)

    return tuple(
        quotient(first, k) + quotient(second, k) - quotient(other, k) - quotient(last, k)
        for k in powers
    )


def run(times, inputs):
    started = perf_counter()
    common, loops, bases, args, lengths, fixed, labels = blank()
    powers = list(chain.from_iterable(lengths))
    h, p, rhs, check = marked(fixed, labels, common["proof"])
    stored = {}
    memberships = []
    columns = {}
    outcomes = []
    for a, index, sources in common["replacements"]:
        if common["classes"][index][:-1] != [27, 22]:
            continue
        v = column(a, powers)
        if v != column(N + Z - a, powers):
            raise ArithmeticError("route")
        row = v[: len(fixed)]
        if row not in stored:
            stored[row] = len(outcomes)
            outcomes.append(check(row))
        columns.setdefault(v, len(columns))
        memberships.append([a, stored[row], columns[v], len(sources)])
    if len(memberships) != 4957:
        raise ArithmeticError("size")
    times["lift"] = perf_counter() - started
    started = perf_counter()
    data = [str(len(columns)), *args, *(" ".join(str(t % 8) for t in v) for v in columns)]
    with TemporaryDirectory(prefix="xxiv-digits-") as tmp:
        result = check_output(
            [build(tmp, "faces", Path(__file__).parent)], input="\n".join(data), text=True
        )
    prices = [list(map(int, r.split())) for r in result.splitlines()]
    if len(prices) != len(columns):
        raise ArithmeticError("orders")
    times["prices"] = perf_counter() - started
    started = perf_counter()
    counts = Counter()
    control = {}
    original = next(r for r in memberships if r[0] == F[0])
    original_win = optimum(prices[original[2]])
    original_repair = outcomes[original[1]][1][0][1]
    direct = []
    pr = Pricing()
    pr.n = 27
    pr.branch = tuple((a, b, len(u.observe(loops, a))) for a, b, w in pr.branch)
    for a, i, j, amount in memberships:
        residue, trial = outcomes[i]
        win = optimum(prices[j])
        corrections = trial[0][1]
        survives = bool(set(corrections) & set(original_repair))
        decision = (win, residue % 8, corrections[0].bit_count(), survives)
        counts[decision] += 1
        control.setdefault(win, (a, i, j))
    # One direct integer check per distinct decision and for the original.
    for a, i, j in [original[:3], *control.values()]:
        extra = loops + [[N, a, Z, ROOT, N]]
        pr.rows = {b: u.observe(extra, b) for b in bases}
        pr._flags.cache_clear()
        pr._column.cache_clear()
        if list(pr.costs(())) != prices[j]:
            raise ArithmeticError("integer comparison")
        direct.append([a, i, j])
    times["check"] = perf_counter() - started
    changes = Counter()
    for a, i, j, k in memberships:
        trial = outcomes[i][1]
        for extra, answers in trial[1:]:
            changes[
                extra, answers[0].bit_count() < trial[0][1][0].bit_count(), answers != trial[0][1]
            ] += 1
    return dict(
        root=ROOT,
        original=original,
        original_win=original_win,
        addresses=[k for k in labels if k[1] >= 0],
        mark=h,
        first=p,
        rhs=rhs,
        members=memberships,
        outcomes=outcomes,
        prices=prices,
        decisions=[[*k, v] for k, v in sorted(counts.items())],
        changes=[[*k, v] for k, v in sorted(changes.items())],
        direct=direct,
    )
