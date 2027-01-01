"""Prescribed attendance, surviving support and paid physical exceptions."""

import functools
import operator
from collections import Counter
from itertools import combinations

from ..sixtyone.rightsets_allowance import (
    FULL,
    fill,
    fixed,
    indices,
    normal_data,
    read,
    sub,
    value,
)
from ..sixtyone.rightsets_clients import minimal
from ._write import emit


def population():
    C = read("rightsets_matrix", 60)["clients"]
    H, N = normal_data(C)
    R = value(C["marginals"])
    examples = []
    for pop, _ in C["examples"]:
        candidates = fixed(pop, C["masks"])
        # A single ordinary client is insufficient for a partition change.
        for i, j, _, v, S in candidates:
            assert 51768 - v >= 2
        examples.append(sorted(candidates, key=lambda row: row[3]))
    gaps = []
    for i, j in combinations(range(8), 2):
        X = C["masks"][i] | C["masks"][j]
        if X == FULL or any(not X & ~U for _, _, U, _ in C["losing"]):
            continue
        gaps.append(
            25048
            if (i, j) == (4, 6)
            else 51768 - C["capacities"][i] - C["capacities"][j]
        )
    assert min(gaps) == 2021
    bank = []
    for i, j, U, _ in C["losing"]:
        A = list(indices(U))
        spare = Counter(A)
        changes = []
        for t in indices(FULL ^ U):
            r = min(
                (r for r in A if r // 8 == t // 8), key=lambda r: (r ^ t).bit_count()
            )
            need = Counter([r])
            for b in (1, 2, 4):
                if (r ^ t) & b:
                    p = min(s for s in A if not (s ^ t) & b and s ^ b in A)
                    need[p] += 1
                    need[p ^ b] -= 1
            q = sub(R, t, 1)
            for s, k in need.items():
                q = sub(q, s, -k)
            assert q == R
            spare |= need
            changes.append([t, sorted(need.items())])

        def test(h, U=U, spare=spare):
            q = R
            for s, k in spare.items():
                q = sub(q, s, k * h)
            if min(q) < 0:
                return None
            try:
                ok, W = fill(U, q, H, N)
            except AssertionError:
                return None
            if ok:
                return [[s, k + spare[s] * h] for s, k in W]

        for h in (
            2020,
            1024,
            512,
            256,
            240,
            200,
            192,
            160,
            144,
            128,
            64,
            32,
            16,
            8,
            4,
            2,
        ):
            W = test(h)
            if W:
                break
        assert W
        bank.append([i, j, h, W, changes])
    return {"control": examples, "gaps": gaps, "bank": bank}


def attendance():
    data = read("rightsets_clients", 61)
    allclients = data["clients"]
    A = sorted(set(functools.reduce(operator.iadd, allclients, [])))
    V = [
        (1 << j, A.index(i), A.index(k))
        for j, (i, k) in enumerate(
            q if len(q) == 2 else (q[0], q[0]) for q in allclients
        )
    ]
    E = [r for r in V if r[1] != r[2]]
    assert len(E) == 15

    def competitors(a):
        return minimal(((1 << 21) - 1) ^ c for c, _ in a["classes"])

    options = [
        (k, mode, competitors(c[mode]))
        for k, c in enumerate(data["coverage"], 1)
        for mode in ("now", "later")
    ]
    profiles = Counter()
    examples = {}
    sums = Counter()
    for mask in range(1 << 15):
        deg = [0] * 6
        bits = 0
        for j, (b, u, v) in enumerate(E):
            if mask >> j & 1:
                deg[u] += 1
                deg[v] += 1
                bits |= b
        isolated = sum(b for b, u, v in V if u == v and not deg[u])

        assert all(
            not m & sum(b for b, u, v in V if u == v) for _, _, M in options for m in M
        )
        costs = [
            (k, mode, min((bits & m).bit_count() for m in M)) for k, mode, M in options
        ]
        for d in range(max(1, max(deg)), min(17, min(deg) + 12) + 1):
            c = 6 * d - sum(deg)
            if not 0 <= 12 * d - c <= 132:
                continue
            sums[d] += 1
            for k, mode, bill in costs:
                maxbill = bill
                key = (d, k, mode, bill, maxbill)
                profiles[key] += 1
                examples.setdefault(key, [bits, deg, isolated])
    return {
        "regular": sorted(sums.items()),
        "prices": [[*k, n, *examples[k]] for k, n in sorted(profiles.items())],
        "competitors": [[k, m, L] for k, m, L in options],
        "controls": data["local"][0]["all"],
        "sites": [r["sites"] for r in data["coverage"]],
    }


def run():
    return {"board": population(), "clients": attendance()}


if __name__ == "__main__":
    emit(run)
