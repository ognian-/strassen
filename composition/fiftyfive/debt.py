"""When an earlier matching can be borrowed from, and at which price."""

from collections import Counter
from itertools import combinations, permutations, product
from time import perf_counter

from ..fiftyfour import fillings, readflags, visits
from ..fiftyfour.common import old, past

CASES = (
    ((26, 51, 23, 64, 45, 72, 0, 0), (36, 66, 14, 37, 24, 45, 0, 0)),
    ((73, 63, 72, 78, 45, 5, 0, 0), (78, 45, 63, 24, 18, 0, 64, 0)),
    ((73, 63, 72, 78, 45, 4, 0, 0), (78, 45, 63, 24, 18, 0, 0, 0)),
)


def fronts(case):
    """Distances and counts by simultaneous breadth-first search of all sources."""
    x, y = case
    tab = [
        [next((z for z in range(4) if (a - b) % 3 ** (z + 1)), 4) for b in y] for a in x
    ]
    u = list(permutations(range(8)))

    def score(p):
        return tuple(sorted(tab[i][j] for i, j in enumerate(p)))

    values = {p: score(p) for p in u}
    src = [p for p in u if max(p[:4]) < 4 and score(p[:4]) == (0, 1, 2, 3)]
    targets = {p for p, h in values.items() if h == (0, 0, 1, 1, 2, 2, 3, 3)}
    init = [p for p in src if values[p][-1] < 4]
    assert src and targets

    def search(first, borrow):
        seen = set(first)
        now = Counter(first)
        sizes = []
        while now:
            hits = now.keys() & targets
            sizes.append(
                [len(now), sum(now.values()), len(hits), sum(now[p] for p in hits)]
            )
            if hits:
                return sizes
            nxt = Counter()
            for word, count in now.items():
                p = list(word)
                for i, j in combinations(range(8), 2):
                    p[i], p[j] = p[j], p[i]
                    q = tuple(p)
                    p[i], p[j] = p[j], p[i]
                    if q not in seen and values[q].count(4) <= borrow:
                        nxt[q] += count
            seen.update(nxt)
            now = nxt
        raise AssertionError

    tables = []
    rev = fillings.profile(4, 4, x, y)
    assert (len(src), len(init), len(targets)) == (
        rev["start"],
        rev["valid"],
        rev["target"],
    )
    for k, first in enumerate((init, src)):
        if not first:
            continue
        rows = [search(first, borrow) for borrow in (0, 1)]
        assert len(rows[0]) - 1 == rev["prices"][k]
        tables.append({"strict": not k, "legal": rows[0], "borrow": rows[1]})
    return {"residues": case, "fronts": tables, "reverse": rev}


def previous():
    z = past(54, "fillings")
    table = []
    for group in z["trees"]:
        row = []
        for valid in (True, False):
            bins = [v for v in group["all"] if (v[0] != -2) == valid]
            bounds = [max(v[j] for v in bins) for j in range(4)]
            assert max(bounds[:2]) <= 4
            row.append([sum(v[-1] for v in bins), bounds])
        table.append([group["size"], *row])
    whole = z["all_cross"]
    assert whole["valid"] == whole["start"] and whole["prices"][0] == 4
    return table


def schedules(fees):
    """Permit at most one displaced old endpoint across each boundary."""
    results = []
    for held in product((0, 1), repeat=len(fees) - 1):
        if any(c > f for c, f in zip(held, fees)):
            continue
        used = [
            f - c + d for f, c, d in zip(fees, held + (0,), (0,) + held, strict=True)
        ]
        results.append((max(used), sum(held), held, used))
    best = min(results)
    return [best, sum(t[0] == best[0] for t in results)]


def release(rec, expected):
    raw = visits.work(rec)
    assert raw["dates"] == expected["dates"]
    policies = []
    for actual, control in zip(raw["results"], expected["results"], strict=True):
        assert actual["costs"] == control["costs"]
        # The group dual in the original algorithm certifies the minimum.
        changes = []
        for j, failed in enumerate(actual["blocked"]):
            for a, lost, lower, paid, hist, _ in failed:
                assert lower == paid
                if paid:
                    changes.append([j + 1, a, lost, paid, hist])
        moves = [z[2] for z in actual["costs"]]
        policies.append(
            [
                actual["first"],
                actual["latest"],
                sum(z[0] for z in actual["costs"]),
                moves,
                changes,
                schedules(moves),
            ]
        )
    return {
        "population": rec["populations"],
        "depth": rec["t"],
        "sign": rec["sign"],
        "policies": policies,
    }


def faults():
    data = readflags.run({}, None)
    out = []
    for item in data:
        rows = item["data"]
        assert len(rows) == 49
        prices = []
        for name in ("trit_risk", "all_risk"):
            assert all(y[name] for y in rows)
            # Fixed three copies versus a single third read after a disagreement.
            prices.append(
                [
                    min(y[name] for y in rows),
                    min(y["bits"] + 2 * y[name] for y in rows),
                    min(y["bits"] + y[name] + 1 for y in rows),
                ]
            )
        out.append([item["lift"], prices])
    return out


def run(times, inputs):
    begin = perf_counter()
    proofs = [fronts(case) for case in CASES]
    times["new swaps"] = perf_counter() - begin
    controls = []
    for rec, v in zip(old("releases"), past(54, "visits"), strict=True):
        begin = perf_counter()
        controls.append(release(rec, v))
        times[str((rec["t"], rec["sign"]))] = perf_counter() - begin
    return {
        "sizes": previous(),
        "proofs": proofs,
        "four_dates": controls,
        "faults": faults(),
    }
