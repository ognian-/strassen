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


def run(times, inputs, minimize=None, originals=False, *, include_basis=False):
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
        # A required nonzero combination cannot be in the span of the common kernel.
        failed = []
        for ids, n, z in common:
            if z or len(ids) != 2:
                continue
            checks = [q for key in ids for q in bank[key]]
            basis = sorted(set(x for x, _, _ in checks))
            L = {}

            def reduce(x, m=0):
                while x and x.bit_length() in L:
                    y, t = L[x.bit_length()]
                    x ^= y
                    m ^= t
                return x, m

            for i, x in enumerate(basis):
                y, b = reduce(x, 1 << i)
                if y:
                    L[y.bit_length()] = y, b

            def quotient(v):
                for i in sorted(L, reverse=True):
                    if v >> (i - 1) & 1:
                        v ^= L[i][0]
                return v

            # Every required pair and its sum must map to nonzero.
            req = {}
            for _, pairs, _ in checks:
                for x, y in pairs:
                    for h in (x, y, x ^ y):
                        req.setdefault(quotient(h), h)

            def possible(G):
                def step(F, used):
                    if not F:
                        return True
                    a, _ = max(F)
                    k = a.bit_length()
                    for u in range(4) if used else (1,):
                        D = set()
                        for v, c in F:
                            if v >> (k - 1) & 1:
                                v ^= a
                                c ^= u
                            if not v and not c:
                                break
                            if v:
                                D.add((v, c))
                        else:
                            if step(D, True):
                                return True
                    return False

                return step({(z, 0) for z in G}, False)

            G = sorted(req)
            assert not possible(G)
            if minimize:
                if originals:
                    args = (req, basis) if include_basis else (req,)
                    failed.append([ids, minimize(G, possible, *args)])
                else:
                    failed.append([ids, minimize(G, possible)])
                continue
            for x in G[:]:
                if not possible(set(G) - {x}):
                    G.remove(x)
            failed.append([ids, basis, [[x, req[x]] for x in G]])
        keys = sorted(bank)
        offers = [(set(g), z) for g, n, z in common if z] + [
            ({k}, plane(bank[k])[1]) for k in keys
        ]
        winner = next(
            [(sorted(g), z) for g, z in subset]
            for n in range(1, 5)
            for subset in combinations(offers, n)
            if set.union(*(g for g, z in subset)) == set(keys)
        )
        return dict(failures=failed, stock=winner)

    return t.run(times, inputs, audit)
