"""Synthesize a replacement plane using all required two-column images."""

from itertools import combinations, product

from ..fortytwo.transport import get, systems, t
from ..twentyfive.transport import solve


def plane(checks):
    # Rebuild both rows simultaneously with an arbitrary invertible
    # local coordinate frame for every required independent pair.
    frames = list(product(range(1, 4), repeat=2))
    pairs = sorted({tuple(sorted(x)) for _, ds, _ in checks for x in ds})
    basis = [(v, 0) for v, _, _ in checks]

    def rec(j, L, R):
        u = solve(L)
        v = solve(R)
        if u is None or v is None:
            return
        if j == len(pairs):
            for _, _, check in checks:
                check([u[0], v[0]])
            return u[0], v[0]
        x, y = pairs[j]
        for p, q in frames:
            if p == q or not j and (p, q) != (1, 2):
                continue
            z = rec(j + 1, L + [(x, p & 1), (y, q & 1)], R + [(x, p >> 1), (y, q >> 1)])
            if z:
                return z

    z = rec(0, basis, basis)
    return len(pairs), z


def run(times, inputs):
    def audit(groups):
        menus, _ = systems(groups)
        keys = [key for key, front in get("transport")["menus"] if key[1] == 170892]
        rows = []
        bank = {}
        for key, choices in zip(keys, menus, strict=True):
            g = groups[tuple(key)]
            results = []
            for code, tests in choices:
                for h, qs in enumerate(tests):
                    if qs == [0]:
                        continue
                    mask, a, b = code[h]
                    checks = [q for i, (_, q) in enumerate(g) if mask >> i & 1]
                    bank[len(rows), mask] = checks
                    size, z = plane(checks)
                    results.append([mask, a, b, size, z])
            rows.append([key, results])
        common = []
        for n in (2, 3, 4):
            for keys in combinations(sorted(bank), n):
                checks = [q for key in keys for q in bank[key]]
                common.append([keys, *plane(checks)])
        return dict(local=rows, common=common)

    return t.run(times, inputs, audit)
