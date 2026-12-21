"""Piecewise continuation costs and addressed Pascal recurrence.

Run with python -B -m composition.piecewise_rdic_pilot at repository root.
This assessment reads completed campaigns only.
"""

import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import chain, combinations, product
from math import comb, factorial, prod
from pathlib import Path
from typing import NamedTuple

from .campaign6 import report_json
from .campaign28 import ARCHIVE
from .twentyeight import rdic
from .twentyseven import rdic as base


class Profile(NamedTuple):
    """Minimum entry budget and actual expenditure on one specified path."""

    need: int
    spent: int

    def at(self, reserve):
        return max(self.need, self.spent + reserve)

    def then(self, suffix):
        return Profile(self.at(suffix.need), self.spent + suffix.spent)


def valuations(n, p):
    assert n > 0 and p > 1
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def contents(d, limit):
    """Positive sorted tuples, with total at most limit."""

    def extend(prefix, left, n):
        if not n:
            yield prefix
            return
        for a in range(prefix[-1] if prefix else 1, left // n + 1):
            yield from extend((*prefix, a), left - a, n - 1)

    yield from extend((), limit, d)


def pascal(d, limit):
    """Count labelled contents. Evaluate each orbit exactly once."""
    hist = Counter()
    facts = list(map(factorial, range(limit + 1)))
    for a in contents(d, limit):
        n = sum(a)
        mult = Counter(a)
        count = facts[d] // prod(facts[t] for t in mult.values())
        denominator = prod(facts[t] for t in a)
        coefficient = facts[n] // denominator
        # An addressed parent for each positive letter, even at equal contents.
        parents = [facts[n - 1] // (denominator // t) for t in a]
        folded = [parents[a.index(t)] * mult[t] for t in mult]
        assert sum(parents) == sum(folded) == coefficient
        for p in (2, 3, 5, 7, 11, 13):
            value = valuations(coefficient, p)
            before = value - min(valuations(t, p) for t in parents)
            after = value - min(valuations(t, p) for t in folded)
            assert before == valuations(n, p) - min(valuations(t, p) for t in a)
            assert after == valuations(n, p) - min(
                valuations(t * m, p) for t, m in mult.items()
            )
            assert 0 <= after <= before
            hist[p, before, after] += count
    return sorted(hist.items())


def original():
    """Reconstruct two finite controls of Theory 186."""
    paths = [a * b for a in (1, 1, -1) for b in (-1, 1)]
    equal = sum(a + c == b + d for a, b, c, d in product(range(5), repeat=4))
    return dict(paths=paths, flat=equal, curved=5**4 - equal)


def verify_source(root):
    """Optional read-only comparison with the poly_complex continuation."""

    def load(name):
        return json.loads((root / (name + ".json")).read_text())

    control = original()
    occurrence = load("theory186-psrdic-occurrence-client")
    signs = {o["id"]: o["sign"] for o in occurrence["occurrences"]}
    assert [
        prod(signs[i] for i in path.split(";"))
        for path in occurrence["addressed_length_two_paths"]
    ] == control["paths"]
    grid = load("theory186-weighted-diamond-census")["clients"]
    weights = set()
    for row in grid:
        a, b, c, d = map(Fraction, row["weights"])
        weights.add((4 * a, 4 * b, 4 * c, 4 * d))
        assert a + c == Fraction(row["left_total"])
        assert b + d == Fraction(row["right_total"])
        assert (a + c == b + d) == row["flat"]
    assert weights == set(product(range(5), repeat=4))
    assert len(grid) == 625 and sum(x["flat"] for x in grid) == control["flat"]
    faces = load("theory191-pascal-valuation-curvature")["faces"]
    pending = {
        (p, n, k)
        for p in (2, 3, 5, 7, 11, 13)
        for n in range(2, 65)
        for k in range(1, n)
    }
    for row in faces:
        p = row["p"]
        n, k = row["face"]
        pending.remove((p, n, k))
        parents = [valuations(comb(n - 1, j), p) for j in (k - 1, k)]
        child = valuations(comb(n, k), p)
        assert row["parents"] == parents and row["child"] == child
        assert row["curvature"] == child - min(parents)
        assert row["strict"] == (child > min(parents))
    assert not pending and sum(x["strict"] for x in faces) == 2108
    return dict(paths=len(control["paths"]), diamonds=len(grid), faces=len(faces))


def solver(offers, opt, keys):
    # Discard only fees impossible even at the largest available balance for
    # this menu and credit count. Actual comparisons use the full bitsets.
    limits = {}
    for (k, _), bits in keys.items():
        for r, attained in enumerate(bits):
            if attained:
                limits[k, r] = max(limits.get((k, r), 0), attained.bit_length() - 1)

    @cache
    def menu(k, r):
        return {
            x: (Profile(t[r], c), u, v)
            for x, c, u, v, *t in offers(k)
            if t[r] <= limits[k, r]
        }

    def path(k, r, x, y, a, b):
        """Specify replies a,b, with the second probe restricted to its live set."""
        f, yes, no = menu(k, r)[x]
        mid = yes if a else no
        if mid is None:
            return
        second = menu(mid, r - a).get(y & mid[0])
        if second is None:
            return
        g, yes, no = second
        end = yes if b else no
        if end is not None:
            return f.then(g), end

    @cache
    def suffixes(k, r):
        """Relevant distinct call budgets, with one shortest realizing transcript."""
        out = {opt(k, r)[0]: ()}
        for x, (f, u, v) in menu(k, r).items():
            for answer, child in enumerate((v, u)):
                continuations = suffixes(child, r - answer) if child else {0: ()}
                for z, trace in continuations.items():
                    need = f.at(z)
                    if need > limits[k, r]:
                        continue
                    candidate = ((x, answer), *trace)
                    if need not in out or (len(candidate), candidate) < (
                        len(out[need]),
                        out[need],
                    ):
                        out[need] = candidate
        return out

    return menu, path, suffixes


def inspect(keys, offers, opt, tools):
    menu, path, suffixes = tools
    counts = Counter()
    examples = {}

    def record(info, group, which, z, mask):
        k, i, r, x, y, a, b, f, g, end, floor = info
        counts[group, which] += 1
        budget = (mask & -mask).bit_length() - 1
        key = group + "/" + which
        entry = (k[0].bit_count(), k, i, r, x, y, a, b, budget, f, g, end, floor, z)
        if key not in examples or entry < examples[key]:
            examples[key] = entry

    for (k, i), bits in keys.items():
        for r, attained in enumerate(bits):
            if not attained:
                continue
            high = attained.bit_length() - 1
            # Probes are the distinct restricted positive masks of XXVIII.
            first = sorted(x for x, (f, u, v) in menu(k, r).items() if f.need <= high)
            for x, y in combinations(first, 2):
                # A nonterminal yes spends a credit. Two cannot occur here.
                for a, b in [(0, 0), (0, 1), (1, 0)] if r else [(0, 0)]:
                    left = path(k, r, x, y, a, b)
                    right = path(k, r, y, x, b, a)
                    if not left or not right:
                        continue
                    f, end = left
                    g, other = right
                    assert end == other
                    lo, hi = sorted((f.need, g.need))
                    if hi > high:
                        continue
                    group = "mixed" if a or b else "no_no"
                    tag = (
                        ("same" if f.spent == g.spent else "different")
                        + "_fee_"
                        + ("same" if f.need == g.need else "different")
                        + "_need"
                    )
                    counts[group, tag] += 1
                    if f == g:
                        continue
                    nxt = r - a - b
                    floor = opt(end, nxt)[0]
                    assert f.at(floor) == f.need and g.at(floor) == g.need
                    # At a common feasible budget the actual suffix is forced along
                    # one branch. The other branch must remain ordinarily solvable.
                    common = attained & (-1 << hi)
                    info = (k, i, r, x, y, a, b, f, g, end, floor)
                    between = attained & ((1 << hi) - (1 << lo))
                    if between:
                        record(
                            info,
                            group,
                            "entry_only_equal_fee"
                            if f.spent == g.spent
                            else "entry_only_unequal_fee",
                            floor,
                            between,
                        )
                    if f.spent == g.spent:
                        continue
                    crossing = (f.need - g.need) * (f.spent - g.spent) < 0
                    if crossing:
                        counts[group, "cross"] += 1
                    found = {}
                    for z in sorted(suffixes(end, nxt)):
                        s, t = f.at(z), g.at(z)
                        diff = common & ((1 << max(s, t)) - (1 << min(s, t)))
                        if diff:
                            found.setdefault("suffix_distinguishes", (z, diff))
                            if f.need == g.need:
                                found.setdefault("entry_tie_broken", (z, diff))
                            if (s - t) * (f.need - g.need) < 0:
                                found.setdefault("reversal", (z, diff))
                    for which, (z, mask) in found.items():
                        record(info, group, which, z, mask)

    witnesses = {}
    for key, entry in sorted(examples.items()):
        _, k, i, r, x, y, a, b, budget, f, g, end, floor, z = entry
        trace = suffixes(end, r - a - b)[z]
        witnesses[key] = dict(
            state=k,
            triple=i,
            credits=r,
            attained=list(base.positions(keys[k, i][r])),
            prefix=rdic.history(keys, offers, k, i, r, budget),
            budget=budget,
            probes=[[x, a], [y, b]],
            profiles=[f, g],
            endpoint=end,
            default=floor,
            suffix=trace,
            reserve=z,
            required=[f.at(z), g.at(z)],
        )
    return dict(
        observations=len(keys),
        counts={
            group: {k: c for (g, k), c in sorted(counts.items()) if g == group}
            for group in ("no_no", "mixed")
        },
        witnesses=witnesses,
    )


def run():
    data, (offers, opt) = rdic.jobs()
    prior = rdic.get("rdic", ARCHIVE)
    rows = list(chain.from_iterable(data.values()))
    out = {}
    for physical in (True, False):
        keys = rdic.advance(rows, offers, 65, physical)
        if physical:
            # Forgetting the physical restoration labels commutes with the
            # forward budget union. Use one continuation recursion for both.
            pooled = {}
            for (k, _i), bits in keys.items():
                dest = pooled.setdefault((k, -1), [0, 0])
                for r, b in enumerate(bits):
                    dest[r] |= b
            tools = solver(offers, opt, keys)
        else:
            assert keys == pooled
        old = prior["panels"][int(physical)]["all"]
        assert len(keys) == old["observations"]
        direct, forced, tag, _ = rdic.obstruction(keys, offers, opt)
        assert [len(direct), len(forced), len(tag)] == [
            old["direct"],
            old["forced"],
            old["by_counts"],
        ]
        out["physical" if physical else "roles"] = inspect(keys, offers, opt, tools)
    return dict(
        original=original(),
        binomial=pascal(2, 64),
        multinomial=pascal(4, 64),
        probes=out,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify-source", type=Path, help="check the original controls only"
    )
    args = parser.parse_args()
    print(
        report_json(verify_source(args.verify_source) if args.verify_source else run())
    )
