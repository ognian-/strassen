"""Sender-only codes on the 20 messages, and two indistinguishable priors."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .cycles import products

PILOT = "01122303324"
MESSAGES = tuple(u for u in range(64) if u.bit_count() == 3)
ALL = frozenset(MESSAGES)


def channel(schedule):
    """Delete two positions literally, retaining leading zeros and multiplicity."""
    words = {u: "".join(str((u >> int(i)) & 1) for i in schedule) for u in MESSAGES}
    rows = defaultdict(Counter)
    for u, w in words.items():
        for i, j in combinations(range(len(w)), 2):
            rows[w[:i] + w[i + 1 : j] + w[j + 1 :]][u] += 1
    graph = {u: set() for u in MESSAGES}
    for row in rows.values():
        for u in row:
            graph[u].update(row.keys() - {u})
    return {u: int(w, 2) for u, w in words.items()}, rows, graph


def proper_tail(graph, values, short):
    """A fixed short class, then two long colours determined by values."""
    if any(graph[u] & short for u in short):
        return False
    if {values[u] for u in short} & {values[u] for u in ALL - short}:
        return False
    reduced = defaultdict(set)
    for u in ALL - short:
        reduced[values[u]].update(values[v] for v in graph[u] - short)
    # A loop is detected as a conflict with our own assigned colour.
    colour = {}
    for u in reduced:
        if u in colour:
            continue
        colour[u] = 0
        stack = [u]
        while stack:
            a = stack.pop()
            for b in reduced[a]:
                if b not in colour:
                    colour[b] = 1 - colour[a]
                    stack.append(b)
                elif colour[b] == colour[a]:
                    return False
    return True


def independent(graph, remaining=ALL):
    yield frozenset()
    while remaining:
        i = min(remaining)
        remaining = remaining - {i}
        for rest in independent(graph, remaining - graph[i]):
            yield rest | {i}


def colours(graph, values):
    """Minimum colours of the contracted graph. Return None on a loop."""
    edges = defaultdict(set)
    for i in graph:
        edges[values[i]].update(values[j] for j in graph[i])
    if any(v in edges[v] for v in edges):
        return None
    order = sorted(edges, key=lambda x: -len(edges[x]))

    def can(k, seen):
        if len(seen) == len(order):
            return True
        i = order[len(seen)]
        used = {seen[j] for j in edges[i] if j in seen}
        return any(can(k, {**seen, i: c}) for c in range(k) if c not in used)

    return next(k for k in range(1, len(order) + 1) if can(k, {}))


def tree_cost(code):
    """Minimize worst reads, then total at that cap. Only original bits cost."""

    @cache
    def visit(block, budget):
        if len({code[u] for u in block}) == 1:
            return 0
        if not budget:
            return float("inf")
        plans = []
        for i in range(6):
            a = frozenset(u for u in block if (u >> i) & 1)
            if a and a != block:
                plans.append(
                    len(block) + visit(a, budget - 1) + visit(block - a, budget - 1)
                )
        return min(plans)

    return next((d, visit(ALL, d)) for d in range(7) if visit(ALL, d) < float("inf"))


def residues(words, graph, widths):
    counts = {}
    for k in widths:
        x = 1 << k
        counts[k] = []
        for sign in (0, 1, -1):
            values = {}
            for u, w in words.items():
                digit = [(w >> i) % x for i in range(0, 11, k)]
                total = sum(v * (sign**i) for i, v in enumerate(digit))
                values[u] = total % (x - sign)
                assert values[u] == w % (x - sign)
            counts[k].append(
                sum(values[i] == values[j] for i in graph for j in graph[i] if i < j)
            )
    return counts


def calibration():
    words, rows, g = channel(PILOT)
    code = {
        u: ("11" if v % 9 == 4 else "10" if v % 9 in (0, 2) else "0")
        for u, v in words.items()
    }
    for row in rows.values():
        assert len(row) == len({code[u] for u in row})
    history = sum(sum(row.values()) for row in rows.values())
    cost = sum(
        weight * len(code[u]) for row in rows.values() for u, weight in row.items()
    )
    edges = sum(map(len, g.values())) // 2
    assert (history, cost, edges) == (1100, 1650, 24)
    assert Counter(code.values()) == {"0": 10, "10": 6, "11": 4}
    triangle = (13, 14, 44)
    conflicts = [
        next(w for w, row in rows.items() if i in row and j in row)
        for i, j in combinations(triangle, 2)
    ]
    assert max(map(len, rows.values())) == 2
    v, _, r = channel(PILOT[::-1])
    return {
        "schedule": PILOT,
        "histories": history,
        "cost": cost,
        "edges": edges,
        "triangle": triangle,
        "common": conflicts,
        "receipt_counts": Counter(map(len, rows.values())),
        "codes": {
            k: sorted(i for i in code if code[i] == k) for k in ("0", "10", "11")
        },
        "contracted": {
            m: colours(g, {u: w % m for u, w in words.items()}) for m in (7, 9, 15)
        },
        "ambiguous": residues(words, g, (1, 2, 3, 4, 5, 9)),
        "reverse": residues(v, r, (3,)),
        "reads": tree_cost(code),
        "length_reads": tree_cost({u: len(s) for u, s in code.items()}),
    }


def census():
    """Global negative tests in C++ and positive checks using Python receipts."""
    with TemporaryDirectory() as td:
        exe = Path(td) / "census"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("supplement.cpp"),
                "-o",
                exe,
            ]
        )
        *pairs, count = check_output([exe], text=True).splitlines()
    n, eligible, tens = map(int, count.split())
    stirling = [1] + [0] * 6
    for _ in range(11):
        stirling = [0] + [r * stirling[r] + stirling[r - 1] for r in range(1, 7)]
    assert n == sum(stirling) == 601492
    winners = {}
    by_modulus = defaultdict(list)
    for line in pairs:
        s, mask = line.split()
        assert s not in winners and len(s) == 11
        short = frozenset(u for j, u in enumerate(MESSAGES) if (int(mask) >> j) & 1)
        w, rows, g = channel(s)
        assert len(short) == 10 and proper_tail(g, dict(zip(MESSAGES, MESSAGES)), short)
        assert short == {63 - u for u in short}
        assert len(set(s)) == 5 and len(set(w.values())) == 20
        for m in range(1, 10):
            if proper_tail(g, {u: v % m for u, v in w.items()}, short):
                by_modulus[m].append(s)
        winners[s] = {
            "short": sorted(short),
            "maximum_list": max(map(len, rows.values())),
        }
    assert dict(by_modulus) == {9: [PILOT]}
    return {
        "schedules": n,
        "with_ten": eligible,
        "tens": tens,
        "winners": winners,
        "lists": Counter(a["maximum_list"] for a in winners.values()),
        "through_nine": by_modulus,
    }


def envelopes(graph, words, feasible, z):
    """Uniform plus signed perturbation. Endpoints suffice for each affine upper bound."""
    data = {}
    for mod, top, slope in ((9, 10, 0), (15, 9, 3)):
        v = {u: w % mod for u, w in words.items()}
        full = [s for s in feasible if not {v[u] for u in s} & {v[u] for u in ALL - s}]
        assert all(
            len(s) <= top and len(s) + abs(sum(z[u] for u in s)) <= top + slope
            for s in full
        )
        realize = {}
        for sign in (-1, 1):
            realize[sign] = min(
                sorted({v[u] for u in s})
                for s in full
                if len(s) == top
                and sum(z[u] for u in s) == sign * slope
                and proper_tail(graph, v, s)
            )
        data[mod] = {
            "independent": len(full),
            "intercept": top,
            "slope": slope,
            "short_residues": realize,
        }
    return data


def exchange():
    """Move the prior in one primitive direction on the same six labels."""
    pairs = ((0, 3), (1, 2), (4, 5))
    # Coefficient signs of (h0-h3)(h1-h2)(h4-h5).
    z = {
        u: (-1) ** sum((u >> j) & 1 for _, j in pairs)
        if all(((u >> i) ^ (u >> j)) & 1 for i, j in pairs)
        else 0
        for u in ALL
    }
    oriented = products(pairs)
    assert any(all(z[u] == s * oriented.get(u, 0) for u in ALL) for s in (-1, 1))
    w, _, g = channel(PILOT)
    for a in range(64):
        if a.bit_count() <= 2:
            assert sum(z[u] for u in ALL if u & a == a) == 0
    third = sum(z[u] * comb(w[u], 3) for u in ALL)
    assert all(comb(w[u], 3) % 3 == (w[u] % 9) // 3 for u in ALL)
    assert third and sum(z[u] * w[u] ** 3 for u in ALL) == 6 * third
    binomial = [sum(z[u] * comb(w[u], k) for u in ALL) % 3 for k in range(6)]
    assert (
        not any(binomial[:5])
        and binomial[5]
        and all(comb(w[u], 5) % 3 == comb(w[u] % 9, 5) % 3 for u in ALL)
    )
    feasible = list(independent(g))
    # A lower bound for arbitrary prefix codes, before requiring two long colours.
    size = max(map(len, feasible))
    assert size == 10 and sum(len(s) == 10 for s in feasible) == 1
    results = {}
    for sign in (-1, 1):
        chosen = [(sign * sum(z[u] for u in s), s) for s in feasible]
        assert (
            max(d for d, _ in chosen) == 4
            and max(d for d, s in chosen if len(s) == 10) == 0
        )
        nine = [
            sorted(s)
            for d, s in chosen
            if d == 4
            and len(s) == 9
            and proper_tail(g, dict(zip(MESSAGES, MESSAGES)), s)
        ]
        assert nine
        results[sign] = min(nine)
    return {
        "pairs": pairs,
        "positive": sorted(u for u in ALL if z[u] == 1),
        "negative": sorted(u for u in ALL if z[u] == -1),
        "independent_sets": len(feasible),
        "third_binomial": third,
        "modulo_three": binomial,
        "short_nines": results,
        "exact_message_weights": "2 +/- z",
        "total": 40,
        "bill": 58,
        "minimax_bill": 60,
        "measurement": envelopes(g, w, feasible, z),
    }


def independent_census(winners):
    with TemporaryDirectory() as td:
        exe = Path(td) / "second"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("independent.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output([exe], text=True).splitlines()
    rows = [line.split() for line in lines]
    assert sorted(row[0] for row in rows if len(row) == 1) == sorted(winners)
    candidates = {row[1] for row in rows if row[0] == "candidate"}
    sizes = {int(a): [int(n), int(k)] for a, n, k in (r for r in rows if len(r) == 3)}
    assert max(sizes) == 10 and sum(n for n, _ in sizes.values()) == 601492
    exceptions = {}
    for s in sorted(candidates - set(winners)):
        _, _, g = channel(s)
        identity = {u: u for u in MESSAGES}
        sets = list(independent(g))
        assert colours(g, identity) == 3 and max(map(len, sets)) == 10
        feasible = max(len(S) for S in sets if proper_tail(g, identity, S))
        assert feasible < 10
        exceptions[s] = {
            "largest_short": feasible,
            "rejected": [sorted(S) for S in sets if len(S) == 10],
        }
    return {
        "by_alpha": sizes,
        "ternary": sum(k for _, k in sizes.values()),
        "exceptions": exceptions,
    }


def run():
    rows = census()
    return {
        "pilot": calibration(),
        "priors": exchange(),
        "enumeration": rows,
        "independent": independent_census(rows["winners"]),
    }
