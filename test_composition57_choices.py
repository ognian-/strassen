"""Independent small checks of the LVII delayed-choice experiments."""

from fractions import Fraction
from functools import reduce
from itertools import combinations, pairwise
from operator import or_
from unittest import TestCase

from composition.fiftyseven.choicesbase import past


def get(tag):
    return past(57, "choices" + tag)


class Choices(TestCase):
    def test_pivot_and_rival(self):
        data = get("marks")
        for row in data["proof"]:
            n = row["order"]
            target = Fraction(31, 3) if n == 1 else Fraction(29 * n, n + 2)
            assert Fraction(row["price"]) == target
            assert min(v for v, m in row["gains"]) == target * row["U"]
            h, b = row["C"][2][0]
            if n > 1:
                assert b - h == 122 * row["U"]
            assert row["shown"] == h + (2 * n + 1) * row["P"][0]
        new = data["controls"]["third"]
        assert min(max(x, y - 28) for x, y in new) - min(x for x, y in new) == 3
        assert {v for g in data["upper"] for v in g.values()} == {"unsat"}
        for x, y, a, b in data["controls"]["supplier"]:
            assert (y + x) % 2 == 0
            for (_, books), v in zip(data["controls"]["books"], (a, b), strict=True):
                assert v == any(2 * i <= x + y and 2 * j <= y - x for i, j in books)

    def test_calendar_successive_drops(self):
        from composition.fiftyseven.choicescalendars import switches

        # Compare every point with the deficit recurrence rather than a horizon formula.
        for c, Q, B in ((3, 24, 7), (4, 7, 5), (12, 3, 7)):
            slopes = list(switches(c, Q, B))
            d = [j * c * Q for j in range(B + 1)]
            for t in range(slopes[-1][1][0] + 2):
                assert d[1:] == [
                    max(a - j * t for j, a in enumerate(lines)) for lines, _ in slopes
                ]
                d = [0] + [v - (v - u + Q - 1) // Q for u, v in pairwise(d)]
        assert get("calendars")["expiry"]["groups"][1] == [2, 3, 371, 28]

    def test_graph_reconstruction_and_splits(self):
        from composition.fiftyseven.choicescalendars import OLD, graphs

        for G, p in zip(graphs(), get("calendars")["punctures"], strict=True):
            C = p["library"]
            assert len(C) == p["total"][-1] == p["total"][1] + 3
            assert all(all(c[i] < 0 or c[i] != c[j] for i, j in G) for c in C)
            for i, j in combinations(range(14), 2):
                if j >= 3:
                    assert ((i, j) in G) == all(c[i] != c[j] or c[i] < 0 for c in C)
            for i in range(14):
                N = {a + b - i for a, b in G if i in (a, b)}
                for F in (OLD, *((q,) for q in OLD)):
                    free = {a + b - i for a, b in F if i in (a, b)}
                    for k in range(1, len(N) + int(len(F) == 1 and bool(free))):
                        for tip in combinations(N, k):
                            root = N - set(tip) | free
                            assert any(
                                c[i] == -1
                                and all(c[a] != c[b] for a, b in F)
                                and len({c[j] for j in tip}) < 3
                                and len({c[j] for j in root}) < 3
                                for c in C
                            )

    def test_warning_paths(self):
        d = get("alarms")
        assert len(d["core"]) == 6 and d["bound"] > 1016
        assert len(d["planes"]) == 2 and len(d["detour"][1]) == 80
        assert all(v[1:] == [0, 0] for v in d["detour"][1])
        for k, (totals, peak, moves, trace) in enumerate(d["scripts"]):
            assert len(moves) == 58 and len(trace) == 59
            assert list(map(max, zip(*trace, strict=True))) == peak == [1016, 30, 35]
            assert list(map(sum, zip(*trace, strict=True))) == totals
            assert (
                (1316, 1707)[k] == totals[k + 1] == sum(s[0][k][0] for s in d["steps"])
            )

    def test_masks_and_programs(self):
        data = get("bridges")
        for s, g in zip(past(57, "outwalk"), data["panels"], strict=True):
            source = s["timing"]["sets"]
            for cut, masks, packing in g:
                options = [p for p, t in source if t >= cut] + [
                    1 << j for j in range(64)
                ]
                assert set(masks) <= set(options)
                assert reduce(or_, masks) == (1 << 64) - 1
                q = sum(1 << j for j in packing)
                assert q.bit_count() == len(masks)
                assert max((m & q).bit_count() for m in options) == 1
        for kind, ledger in data["programs"].items():
            for u, v, trials in ledger:
                for cap, count, fee, length, path in trials:
                    assert sorted(path[0][:2]) == list(u) and sorted(
                        path[-1][:2]
                    ) == list(v)
                    assert length == len(path) - 1
                    for a, b in pairwise(path):
                        i, j = [i for i in range(len(a)) if a[i] != b[i]]
                        assert i + 1 == j and a[i] == b[j] and a[j] == b[i]

                    def pay(s, compiler=kind == "comp"):
                        if compiler:
                            return 2 * int(int(s[0]) // 2 != int(s[1]) // 2)
                        return sum(
                            s[:2].count(c) - s[:2].count(c.lower()) for c in "AB"
                        )

                    charges = list(map(pay, path))
                    assert (
                        max(charges) == cap
                        and sum(charges) == fee
                        and sum(bool(c) for c in charges) == count
                    )

    def test_preview_break_even(self):
        for g, pair in zip(
            get("adaptive"), (("9/17", "268/311"), ("116/139", "115/104")), strict=True
        ):
            for d, t in zip(g, pair, strict=True):
                assert d["threshold"] == t
                for x, b, n in d["trace"]:
                    assert b + n * Fraction(t) >= d["trace"][-1][1]
                assert d["trace"][-1][2] == 0
                assert d["pay"][3]["fee"] == "1"
        for rec in get("pilots"):
            assert rec["ambiguity"][1][-1] == ([1, 2] if rec["order"] else [5, 10])

    def test_box_obstructions(self):
        z = get("boxes")
        assert len(z["box"]["lower"]) == 45
        assert z["capacity"]["hole"] == [45, 44, 46, 43]
        assert z["capacity"]["target"][-1] == 59
        assert z["capacity"]["middle"][-1] == 58
        assert z["capacity"]["other"][-1] == 58
        assert z["capacity"]["middle"][1] > z["capacity"]["middle"][-1]

    def test_positive_writes(self):
        p = get("lists")
        assert len(p["frontier"]) == 60
        assert all(row[3] for *_, g in p["frontier"] for row in g)
        chosen = next(g for a, b, c, g in p["frontier"] if not a and b and c == 15)
        assert min((16 * (l + t) + 22 * n, n) for n, l, t, _ in chosen) == (312, 4)
        assert min((32 * l + 22 * n, n) for n, l, t, _ in chosen) == (332, 2)
        assert len(p["clue"]["best"]) == 6
        for v, code, jobs in p["clue"]["best"]:
            assert (
                v == 276 and set(code) == set(range(4)) and set(jobs) == {7, 11, 13, 14}
            )

    def test_deadline_books(self):
        d = get("prices")
        for sh, t, depth, F in d["panels"]:
            assert depth == 12
            for b, (c, p, q, (addresses, _, _), check) in enumerate(F):
                assert (
                    check[0] == c
                    and max(
                        max(x + y for x, y in zip(p, t, strict=True)), depth + max(q)
                    )
                    == c
                )
                for (i, u), (j, v) in combinations(addresses, 2):
                    assert (u ^ v).bit_count() >= 1 + int(i in p) + int(j in p)
                assert all(x < 1 << b for i, x in addresses)
            assert F[0][0] == F[1][0] == (19 if sh[0] == 4 else 18)
        for k, l, r in d["lower"]:
            assert l == (8 if k[0] == 4 else 9) and r[0] == 0
