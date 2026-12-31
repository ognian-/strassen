"""Read the named requests and choose real merges before learning the permutation."""

import argparse
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

from ..context.driver.pilot import histories

ROOT = Path(__file__).resolve().parents[2]


def names():
    def ids(path):
        return re.findall(
            r"^\| `([a-z0-9-]+)` \|",
            (ROOT / "composition" / path).read_text(),
            re.MULTILINE,
        )

    rows = ids("context/driver/frontier.md")
    assert len(set(rows)) == len(rows) == 57 and set(rows + ["irreducibility"]) == set(
        ids("campaign60_plan.md")
    )
    return rows + ["irreducibility"]


def damage(x, y):
    # Late permutation after the decision. Coordinates may be absent from both supports.
    a, b = (x & ~y).bit_count(), (y & ~x).bit_count()
    return abs(a - b) <= 1 and min(a, b) <= 2


def swap(x, i, j):
    return x ^ (((x >> i) ^ (x >> j)) & 1) * ((1 << i) | (1 << j))


def radius(x, n):
    return {x} | {swap(x, i, j) for i, j in combinations(range(n), 2)}


def verify(words, n):
    received = set()
    for x in words:
        cloud = {(z & ~(1 << j), j) for z in radius(x, n) for j in range(n)}
        assert received.isdisjoint(cloud)
        received |= cloud
    assert not any(damage(x, y) for x, y in combinations(words, 2))
    return len(received)


def constellation():
    def cycle(x):
        return [((x << i) | (x >> (13 - i))) & 8191 for i in range(13)]

    return [
        0,
        3,
        *cycle(83),
        *cycle(427),
        *cycle(633),
        *(8191 - x for x in cycle(151)),
        *(8191 - (7 << (3 * i)) for i in range(4)),
        8190,
    ]


def routes():
    ids = names()
    bank = constellation()
    assert len(bank) == 59
    rows = [
        {"id": k, "clean": i, "early": i * 2 + (i.bit_count() & 1), "late": bank[i]}
        for i, k in enumerate(ids)
    ]
    assert (
        min((a["early"] ^ b["early"]).bit_count() for a, b in combinations(rows, 2))
        == 2
    )
    # references with a common hardware fault and even unrelated erasure addresses
    calibration = set()
    references = [sum(((j >> k) & 1) << j for j in range(7)) for k in range(3)]
    for i, j in [(0, 0), *combinations(range(7), 2)]:
        signs = []
        for r in references:
            image = swap(r, i, j)
            for e in range(7):
                kept = image & ~(1 << e)
                assert kept + ((r.bit_count() - kept.bit_count()) << e) == image
            signs.append(image)
        calibration.add(tuple(signs))
    assert len(calibration) == 22
    return {
        "rows": rows,
        "spare": bank[-1],
        "weights": dict(sorted(Counter(i.bit_count() for i in bank).items())),
        "received": verify(bank, 13),
        "reference": references,
        "permutations": len(calibration),
    }


def records():
    sample = json.loads((ROOT / "artifacts/campaign49/obstructions.json").read_text())
    groups = {}
    for j, (_, record) in enumerate(sample, 1):
        a = record[-1]
        h = histories(a)
        assert sorted({len(a) - len(t) for t in h}) == [2, 3]
        f = tuple(sorted({t[0] for t in h if len(t) == len(a) - 2}))
        q = tuple(sorted({u for t in h for u in t}))
        groups.setdefault((len(a), q, f), []).append(j)
    return [
        {"size": n, "events": q, "actions": f, "ids": js}
        for (n, q, f), js in groups.items()
    ]


def obstructions(rows):
    # For this population the only non-singleton choice on four inputs is case 28.
    return [
        (i, j)
        for i, j in combinations(range(len(rows)), 2)
        if set(rows[i]["actions"]).isdisjoint(rows[j]["actions"])
    ]


def signatures(rows, columns):
    return [
        sum((1 << i) for i, e in enumerate(columns) if e in r["events"]) for r in rows
    ]


def costs(rows):
    universe = sorted({x for r in rows for x in r["events"]})
    pairs = obstructions(rows)

    def unseen(cols, hit):
        words = signatures(rows, cols)
        return [
            [rows[i]["ids"][0], rows[j]["ids"][0]]
            for i, j in pairs
            if hit(words[i], words[j])
        ]

    def minimum(hit):
        for k in range(len(universe) + 1):
            good = [q for q in combinations(universe, k) if not unseen(q, hit)]
            if good:
                return {"number": k, "first": good[0], "choices": len(good)}

    return {
        "universe": universe,
        "size": len(pairs),
        "initial": unseen([e for e in universe if e.bit_count() == 2], int.__eq__),
        "clean": minimum(int.__eq__),
        "early": minimum(lambda x, y: (x ^ y).bit_count() <= 1),
        "late": minimum(damage),
        "blind": unseen(universe, damage),
    }


def repeat(rows, limit):
    # A branch dies as soon as the last multiplicity in a failed test is set.
    keys = (7, 5, 11, 12, 13, 3, 10, 6, 14)
    places = set(keys)
    assert places == set.union(*(set(r["events"]) for r in rows))
    tests = [[] for _ in keys]
    for i, j in obstructions(rows):
        x, y = set(rows[i]["events"]), set(rows[j]["events"])
        a, b = [tuple(keys.index(j) for j in sorted(s)) for s in (x - y, y - x)]
        tests[max(*a, *b)].append((a, b))

    counts = [0] * len(keys)
    visits = [0] * len(keys)
    best = limit
    answer = []

    def extend(k, used):
        nonlocal best
        if k == len(keys):
            if used < best:
                answer.clear()
            best = used
            answer.append([e for e, q in sorted(zip(keys, counts)) for _ in range(q)])
            return
        for z in range(best - used + 1):
            if used + z > best:
                break
            visits[k] += 1
            counts[k] = z
            for left, right in tests[k]:
                a = sum(counts[x] for x in left)
                b = sum(counts[x] for x in right)
                if abs(a - b) <= 1 and min(a, b) <= 2:
                    break
            else:
                extend(k + 1, used + z)

    extend(0, 0)
    return {
        "order": keys,
        "visits": visits,
        "price": best if answer else None,
        "solutions": sorted(answer),
    }


def true_loss(rows):
    # Underlying slot exchange performed before ALL event measurements.
    table = {}
    for i, r in enumerate(rows):
        for a, b in [(0, 0), *combinations(range(4), 2)]:
            sig = tuple(sorted(swap(x, a, b) for x in r["events"]))
            table.setdefault(sig, []).append((i, (a, b)))
    bad = []
    for sig, values in table.items():
        for (i, u), (j, v) in combinations(values, 2):
            if set(rows[i]["actions"]).isdisjoint(rows[j]["actions"]):
                bad.append((rows[i]["ids"][0], rows[j]["ids"][0], u, v, sig))
    return {
        "distinct": len(table),
        "collisions": len(bad),
        "first": min(bad) if bad else None,
    }


def common_actions(rows, words, n):
    # Directly test whole intersections even where pairwise feasibility would suffice.
    seen = {}
    for r, x in zip(rows, words, strict=True):
        for z in radius(x, n):
            for j in range(n):
                address = (z & ~(1 << j), j)
                seen.setdefault(address, set(r["actions"])).intersection_update(
                    r["actions"]
                )
    assert all(seen.values())
    return {"observed": len(seen), "ties": sum(len(t) > 1 for t in seen.values())}


def actual():
    table = records()
    rows = [r for r in table if r["size"] == 4]
    bigger = [r for r in table if r["size"] == 5]
    assert set.intersection(*(set(r["actions"]) for r in bigger)) == {3}
    assert [r["ids"] for r in rows if len(r["actions"]) != 1] == [[28]]
    # Send the cheapest named next action, even when it is a choice.
    bank = [0, 3, 15, 113, 126]
    verify(bank, 7)
    labels = sorted({min(r["actions"]) for r in rows})
    assert labels == [3, 5, 6, 10, 12]
    packed = common_actions(
        rows, [bank[labels.index(min(r["actions"]))] for r in rows], 7
    )
    report = costs(rows)
    raw = repeat(rows, 12)
    assert raw["price"] == 12 and len(raw["solutions"]) == 10
    raw["direct"] = [
        common_actions(rows, signatures(rows, c), len(c)) for c in raw["solutions"]
    ]
    checks = true_loss(rows)
    assert tuple(sorted(swap(x, 1, 2) for x in rows[0]["events"])) == rows[8]["events"]
    return {
        "records": table,
        "full": report,
        "raw": raw,
        "packed": packed,
        "choices": labels,
        "letters": bank,
        "hidden_slots": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(
        json.dumps({"routes": routes(), "merges": actual()}, sort_keys=True, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()
