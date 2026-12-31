"""Reduce physical travel for an installation serving every pair of interior holes."""

import argparse
import json
import subprocess
import tempfile
from functools import reduce
from itertools import combinations, pairwise
from operator import xor
from pathlib import Path

from .sphere import edge, lift_walk, rank, reduced, signature, sphere

ORDER = list(combinations(range(4), 2))


def layout(adj):
    # At flag j there are four outer vertices. A mixed vertex on an edge meets exactly two.
    stars = {}
    for j in range(1, 15):
        p = sorted(v for v in adj[j] if len(adj[v]) == 4)
        assert len(p) == 4
        pairs = []
        for i, k in ORDER:
            (s,) = (adj[p[i]] & adj[p[k]]) - {j}
            assert len(adj[s]) == 6
            pairs.append((p[i], s, p[k]))
        stars[j] = pairs
    assert {
        edge(i, s) for star in stars.values() for x, s, z in star for i in (x, z)
    } == {(i, j) for i in range(15, 113) for j in adj[i] if j > i}
    return stars


def shortest(adj, labels, z):
    # A missing pair must be adjacent. Up to 13 visits this forces a simple 12-cycle after deleting stays.
    group = set(range(1, 15))
    tally = [0, 0]
    full = []

    def visit(path):
        i = path[-1]
        if len(path) == 12 and path[0] in adj[i]:
            j, k = group - set(path)
            tally[int(k in adj[j])] += 1
        if len(path) == 14 and path[0] in adj[i]:
            full.append(path)
        for x in sorted(adj[i] & group):
            if x > path[0] and x not in path:
                visit([*path, x])

    for u in sorted(group):
        visit([u])
    assert tally == [112, 0] and len(full) == 48
    h = full[0]
    out = []
    mixed = [min(v for v in adj[i] & adj[j] if v >= 15) for i, j in pairwise(h + h[:1])]
    for k, j in enumerate(h):
        (x,) = (adj[mixed[k - 1]] & adj[mixed[k]]) - {j}
        assert len(adj[x]) == 4
        out.extend((x, mixed[k]))
    vector = signature(out, labels)
    assert len(set(out)) == 28
    assert all(
        vector & (z[i] | z[j])
        for i, j in combinations(range(1, 15), 2)
        if j not in adj[i]
    )
    return out


def column_bank(paths):
    rows = {}
    for j, p in enumerate(paths):
        for i, k in pairwise(p + p[:1]):
            e = edge(i, k)
            rows[e] = rows.get(e, 0) ^ (1 << j)
    return rows


def block(rows, star):
    return [rows.get(edge(i, s), 0) for x, s, y in star for i in (x, y)]


def shorten(binary, stars, paths, adj, labels, tree, wires, z):
    rows = column_bank(paths)
    args = [block(rows, star) for star in stars.values()]
    data = "".join(" ".join(map(str, row)) + "\n" for row in args)
    out = subprocess.check_output([binary], input=data, text=True)
    results = [list(map(int, line.split())) for line in out.splitlines()]
    revised = {}
    for old, star, answer in zip(args, stars.values(), results, strict=True):
        price, count, x, y, w = answer
        p = [u ^ v for u, v in zip(old[::2], old[1::2], strict=True)]
        assert rank(old) == 8 and rank(p) == 5 and reduce(xor, p) == 0
        assert rank([*p, old[0], old[2], old[6]]) == 8
        assert count > 0 and rank([*p, x, y, w]) == rank([*old, x, y, w]) == 8
        left = [x, y, x ^ y, w, x ^ w ^ p[0], y ^ w ^ p[1] ^ p[3]]
        for k, (i, s, j) in enumerate(star):
            revised[edge(i, s)] = left[k]
            revised[edge(j, s)] = left[k] ^ p[k]
        local = block(revised, star)
        assert price == sum(v.bit_count() for v in local)
        assert all(not v.bit_count() % 2 for v in local)
    assert all(
        reduce(xor, (v for e, v in revised.items() if vertex in e)) == 0
        for vertex in range(15, 113)
    )
    new = [
        lift_walk(adj, tree, wires, [(revised[e] >> k) & 1 for e in wires])
        for k in range(17)
    ]
    check = column_bank(new)
    assert all(check.get(e, 0) == v for e, v in revised.items())
    signals = [signature(p, labels) for p in new]
    assert reduce(xor, signals) == 0 and rank(signals) == 16
    for i, j in combinations(range(15), 2):
        assert rank(v & (z[i] | z[j]) for v in signals) == (14 if j in adj[i] else 16)
    return {
        "minimum": sum(r[0] for r in results),
        "details": results,
        "steps": list(map(len, new)),
        "walks": new,
    }


def cheaper(paths, stars, adj, tree, wires):
    rows = column_bank(paths)
    widths = []
    totals = []
    for j in range(16):
        costs = labels = 0
        for star in stars.values():
            terms = [(x >> j) & 1 for x in block(rows, star)]
            costs = (costs << 12) + sum(a << k for k, a in enumerate(terms))
            labels = (labels << 6) + sum(
                (a ^ b) << k
                for k, (a, b) in enumerate(zip(terms[::2], terms[1::2], strict=True))
            )
        widths.append(costs)
        totals.append(labels)
    lo = [0]
    hi = [0]
    for x, y in zip(widths, totals, strict=True):
        lo.extend([a ^ x for a in lo])
        hi.extend([a ^ y for a in hi])
    costs = [2 * x.bit_count() + 5 * y.bit_count() for x, y in zip(lo, hi, strict=True)]
    bank = []
    for i in sorted(range(1, 65536), key=costs.__getitem__):
        if len(reduced([*bank, i])) > len(bank):
            bank.append(i)
        if len(bank) == 16:
            break
    bank.append(reduce(xor, bank))
    # Replace two rows by a cheaper pair with the same sum and full rank.
    for _ in range(8):
        changed = False
        for i, j in combinations(range(17), 2):
            q = bank[i] ^ bank[j]
            prev = costs[bank[i]] + costs[bank[j]]
            remaining = [r for k, r in enumerate(bank) if k not in (i, j)]
            piv = reduced(remaining)
            normal = 1 << next(k for k in range(16) if k not in piv)
            for k, x in sorted(piv.items()):
                normal ^= ((normal & x).bit_count() % 2) << k
            for u in range(1, 65536):
                if costs[u] + costs[u ^ q] < prev and (normal & u).bit_count() % 2:
                    bank[i], bank[j] = u, u ^ q
                    changed = True
                    break
            if changed:
                break
        if not changed:
            break
    assert rank(bank) == 16 and reduce(xor, bank) == 0
    return bank, [
        lift_walk(
            adj, tree, wires, [(r & rows.get(e, 0)).bit_count() % 2 for e in wires]
        )
        for r in bank
    ]


def run():
    adj, _, _, _, labels, tree, wires, _cycles, z = sphere()
    paths = json.loads(
        (
            Path(__file__).resolve().parents[2] / "artifacts/campaign60/sphere.json"
        ).read_text()
    )["walks"]
    stars = layout(adj)
    example = shortest(adj, labels, z)
    bank, alt = cheaper(paths, stars, adj, tree, wires)
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "ports"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-mpopcnt",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(binary),
            ],
            check=True,
        )
        a, b = [
            shorten(binary, stars, p, adj, labels, tree, wires, z) for p in (paths, alt)
        ]
    return {
        "first": a,
        "recombined": b,
        "alternatives": bank,
        "before": list(map(len, alt)),
        "shortest": example,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
