"""Minimum checkpoint lists under prefix deadlines and named queries."""

from bisect import bisect_right
from itertools import accumulate
from math import prod

from ._chronos import D, H, N, block, pilot, work


def plan(P, b):
    # Edges i->j cover the nonempty interval [i,j). A saved state
    # at slot i restores every requested start there by paid replay.
    n = len(P)
    Y = list(accumulate(P, initial=0))

    def charge(i, j):
        return Y[j] - Y[i] - (j - i) * P[i]

    end = []
    j = 0
    checks = 0
    for v in P:
        while j < n:
            checks += 1
            if P[j] > v + b:
                break
            j += 1
        end.append(j)
    visits = 0
    count = [0] * (n + 1)
    cost = [0] * (n + 1)
    ways = [0] * n + [1]
    short = [0] * n + [1]
    choices = [[] for _ in range(n)]
    for i in reversed(range(n)):
        # Later starts can only need fewer segments. Keep all equal-length routes.
        count[i] = 1 + count[end[i]]
        price = None
        for j in range(end[i], i, -1):
            visits += 1
            if count[j] + 1 != count[i]:
                break
            short[i] += short[j]
            z = cost[j] + charge(i, j)
            if price is None or z < price:
                price = z
                ways[i] = 0
                choices[i] = []
            if z == price:
                ways[i] += ways[j]
                choices[i].append(j)
        cost[i] = price

    def select(index):
        assert 0 <= index < ways[0]
        u = 0
        out = []
        while u < n:
            out.append(u)
            for v in choices[u]:
                if index < ways[v]:
                    u = v
                    break
                index -= ways[v]
            else:
                raise AssertionError
        assert not index
        return out

    def rank(path):
        value = 0
        for u, w in zip(path, [*path[1:], n]):
            for v in choices[u]:
                if v == w:
                    break
                value += ways[v]
            else:
                raise AssertionError
        return value

    greedy = 0
    i = 0
    steps = 0
    while i < n:
        greedy += charge(i, end[i])
        i = end[i]
        steps += 1
    assert steps == count[0] and greedy >= cost[0]
    for k in {0, ways[0] // 2, ways[0] - 1}:
        assert rank(select(k)) == k
    return {
        "size": count[0],
        "construction": [checks, visits],
        "largest_count_bits": max(max(short), max(ways)).bit_length(),
        "minimal_lists": short[0],
        "least_total": cost[0],
        "greedy_total": greedy,
        "ties": ways[0],
        "route": select(0),
    }


def token(s):
    f = s[4:]
    assert sum(f) <= 1
    return f.index(1) + 1 if any(f) else 0


def pack(s, base):
    x = token(s)
    for v, b in zip(s, base):
        assert 0 <= v < b
        x = x * b + v
    return x


def unpack(x, base):
    v = []
    for b in reversed(base):
        x, u = divmod(x, b)
        v.append(u)
    assert 0 <= x <= 6
    return tuple(reversed(v)) + tuple(int(x == j) for j in range(1, 7))


def address(path, i):
    l, r, c = 0, len(path), 0
    while l < r:
        c += 1
        m = (l + r) // 2
        if path[m] <= i:
            l = m + 1
        else:
            r = m
    return path[l - 1], c


def serve(off):
    x, r, w, _ = block(off)
    costs = work(r, w)
    P = costs["tests"][:N]
    base = [max(v) + 1 for v in list(zip(*r[:N]))[:4]]
    packed = (7 * prod(base) - 1).bit_length()
    raw = max(x[:N]).bit_length()
    payload = r[:N]
    assert all(unpack(pack(s, base), base) == s for s in payload)
    services = []
    # First obtain start prices. Charge a second pass for copying the chosen states.
    # Include the 12-bit address of zero too. No first record is donated.
    direct = sum(P)
    for b in (0, 16, 64, 256, 1024, 4096, P[-1]):
        t = plan(P, b)
        path = t.pop("route")
        saved = {i: pack(payload[i], base) for i in path}
        z = 0
        loads = 0
        cmax = 0
        peak = 0
        replay = 0
        reads = 0
        writes = 0
        for i in range(N):
            j, c = address(path, i)
            assert c and j == path[bisect_right(path, i) - 1]
            z += c
            loads += 1
            cmax = max(cmax, c)
            replay += P[i] - P[j]
            peak = max(peak, P[i] - P[j])
            reads += costs["reads"][i] - costs["reads"][j]
            writes += costs["writes"][i] - costs["writes"][j]
            assert unpack(saved[j], base) == r[j]
        # Check each edge of each segment directly. Prefixes use the very
        # same deterministic path, including any query falling at a cut.
        for j, k in zip(path, [*path[1:], N]):
            s = unpack(saved[j], base)
            for i in range(j, k - 1):
                q = pilot.enabled(s)[0]
                s = pilot.step(s, q)
                assert q == w[i] and s == r[i + 1]
        assert peak <= b and replay == t["least_total"]
        setup = 2 * P[-1] + N + sum(t["construction"]) + len(path)
        saving = direct - replay - z - loads
        life = setup * N // saving + 1 if saving > 0 else None
        t.update(
            {
                "budget": b,
                "peak": peak,
                "lookup": [z, cmax],
                "loads": loads,
                "register_updates": [reads, writes],
                "index_bits": [len(path) * (12 + packed), len(path) * (12 + raw)],
                "installation": setup,
                "expected_break_even": life,
                "one_pass_bill": setup + replay + z + loads,
                "path": path if len(path) < 200 else [*path[:4], "..", *path[-4:]],
            }
        )
        services.append(t)
    return {
        "start": off,
        "header_radices": base,
        "widths": [packed, raw],
        "lookup_address": 12,
        "full_prefix": direct,
        "profile_setup": [v[N - 1] for v in costs.values()],
        "prefix_from_start_2": sum(block(0)[2]) if off else 0,
        "common_tail": [sum(v[i + H] - v[i] for i in range(N)) for v in costs.values()],
        "arrival_reads": 10 * H * N,
        "services": services,
    }


def run(times, inputs):
    return [serve(k) for k in (0, D)]
