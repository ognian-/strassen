"""Price of the twenty-fifth answer and admissible signal names."""

import argparse
import json
import subprocess
import tempfile
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from ..sixty.movement_cohort import bits, cap, initial, records
from ..sixty.movement_deadline import good


def arrange(size, special=False, rates=False):
    return 16 * size + cap(size) + (3 if rates else 8 * int(special))


def price(x):
    return (x & 15) - 3


def decide(h, k, b, owed, policies, special=None):
    if special is None:
        return policies["finite"][h, k, b, owed]
    return policies["solo"][h, k, b, 0]


def verify(policies):
    """Check all reachable winning policy nodes and recompute each small suffix."""
    used = defaultdict(list)
    micro = set()

    @cache
    def trace(h, k, b):
        action = good(h, k, b)
        assert action is not None
        if not action:
            return
        i, m = action
        micro.add((h, k, b, i, m))
        s, q = h[i]
        r = h[:i] + h[i + 1 :]
        trace(r, k - 1, b - 1 - bits(m))
        trace(tuple(sorted(r + (((s - m, q - 1),) if m < s else ()))), k, b - 1)

    @cache
    def visit(h, k, b, owed, solo):
        assert 0 <= b <= 29 and 0 <= k <= len(h) and owed in (0, 1)
        sizes = tuple(x >> 4 for x in h)
        total = records(sizes, k)
        if not k or k == len(h):
            excess = owed
            if k:
                b -= sum(map(bits, sizes))
                for x in h:
                    excess = max(excess, bits(x >> 4) - ((x & 7) if solo else price(x)))
            assert excess <= 1 - int(solo) and b >= 2 * excess
            return Counter({(29 - b, excess): total})
        if solo and b <= 5:
            for a in range(2):
                suffix = tuple(
                    sorted((x >> 4, (x & 7) if ((x >> 3) & 1) == a else 7) for x in h)
                )
                trace(suffix, k, b)
            return Counter({(-1, 0): total})
        i, m = decide(h, k, b, owed, policies, True if solo else None)
        assert 0 <= i < len(h)
        used["solo" if solo else "finite"].append([k, b, owed, i, m, *h])
        p = h[i] >> 4
        q = (h[i] & 7) if solo else price(h[i])
        rank = 1 + bits(m)
        assert 0 < m <= p and rank - q <= 1 - int(solo)
        r = h[:i] + h[i + 1 :]
        v = tuple(sorted(r + ((h[i] - 16 * m - 1,) if m < p else ())))
        pos = visit(r, k - 1, b - rank, max(owed, rank - q), solo)
        neg = visit(v, k, b - 1, max(owed, 1 - q), solo)
        out = Counter({a: m * n for a, n in pos.items()}) + neg
        assert sum(out.values()) == total
        return out

    sizes = (4, 5, 7, 8, 9, 9, 9, 10, 10, 11, 15)
    finite = visit(tuple(arrange(s, rates=True) for s in sizes), 6, 29, 0, False)
    r = list(sizes)
    r.remove(10)
    r.remove(9)
    h = tuple(sorted([arrange(s) for s in r] + [arrange(10, True)]))
    v = tuple(sorted(h + (arrange(9) - 129,)))
    solo = visit(h, 5, 25, 0, True)
    rest = visit(v, 6, 28, 0, True)
    assert (
        8 * sum(solo.values()) + sum(rest.values()) == sum(finite.values()) == 185464547
    )
    return {
        "policies": {kind: sorted(nodes) for kind, nodes in used.items()},
        "leaves": [[d, u, n] for (d, u), n in sorted(finite.items())],
        "post": sorted(micro),
    }


def physical(data, policies, special=None, opening=None, reverse=False, answer=None):
    # order tied physical names by either ascending or descending archive index
    groups = {
        i: (arrange(s, i == special, special is None), r)
        for i, (_, s, r) in enumerate(data)
    }
    tape = []

    def rank(i, m, r):
        assert 0 <= r < m
        tape.extend([i, (r >> d) & 1] for d in reversed(range(bits(m))))

    k = 6
    owed = 0
    while k:
        assert k == sum(r >= 0 for _, r in groups.values())
        if len(groups) == k:
            for i, (x, r) in sorted(groups.items()):
                rank(i, x >> 4, r)
            break
        b = 29 - len(tape)
        if opening is not None and b == 29:
            i, m = opening, 8
        else:
            if special is not None and b <= 5:

                def key(i):
                    x = groups[i][0]
                    return x >> 4, (x & 7) if (i == special) == bool(answer) else 7

                order = sorted(groups, key=lambda i: (key(i), -i if reverse else i))
                u, m = good(tuple(map(key, order)), k, b)
            else:
                order = sorted(
                    groups, key=lambda i: (groups[i][0], -i if reverse else i)
                )
                u, m = decide(
                    tuple(groups[i][0] for i in order), k, b, owed, policies, special
                )
            i = order[u]
        x, r = groups.pop(i)
        yes = 0 <= r < m
        tape.append([i, int(yes)])
        if special is None:
            owed = max(owed, 1 + bits(m) * yes - price(x))
        if yes:
            rank(i, m, r)
            k -= 1
        elif x >> 4 > m:
            groups[i] = (x - 16 * m - 1, r - m if r >= 0 else -1)
    n = len(tape)
    uses = Counter(i for i, _ in tape)
    assert n <= 29
    for i, (_, s, _) in enumerate(data):
        e = uses[i] - cap(s)
        if special is None:
            assert e <= 1 and n + 2 * e <= 29
        elif bool(answer) == (i == special):
            assert e <= 0
    return [
        special,
        opening,
        int(reverse),
        answer,
        n,
        [uses[i] for i in range(len(data))],
        tape,
    ]


def run(exe):
    base = initial()
    data = base["physical"]
    stats = defaultdict(list)
    policies = defaultdict(dict)
    for line in subprocess.check_output([exe], text=True).splitlines():
        p, *rest = line.split()
        row = list(map(int, rest))
        if p in ("finite", "solo"):
            k, b, owed, i, m, *h = row
            policies[p][tuple(h), k, b, owed] = i, m
        else:
            stats[p].append(row)
    assert [a[:3] for a in stats["test"]] == [[29, 2, 1], [25, 3, 0]]
    assert len(stats["one"]) == 36
    for idle, z, s, same, pos, neg, _ in stats["one"]:
        assert (pos, neg) == (s == 10 or z == 10, s == 9 and z == 10)
    result = verify(policies)
    tapes = []
    for rev in (False, True):
        tapes.append(physical(data, policies, reverse=rev))
        for z, (_, sz, _) in enumerate(data):
            if sz != 10:
                continue
            for i, (_, si, _) in enumerate(data):
                if si == 9:
                    for a in (0, 1):
                        tapes.append(physical(data, policies, z, i, rev, a))
                    assert tapes[-2][-1][:24] == tapes[-1][-1][:24]
    return {"archive": base, **stats, **result, "tapes": tapes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    arg = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d) / "tariff"
        subprocess.run(
            ["g++", "-std=c++20", "-O2", Path(__file__).with_suffix(".cpp"), "-o", exe],
            check=True,
        )
        result = run(exe)
    Path(arg.out).write_text(
        json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    main()
