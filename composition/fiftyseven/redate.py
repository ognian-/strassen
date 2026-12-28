"""Losing a timestamp or a reading and paying for a physical detour."""

from collections import Counter
from functools import cache
from math import gcd

from sympy import Matrix, primerange
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftysix import itinerary as it
from ..fiftysix.highroute import next_step
from ..fiftysix.rebase import edits, evaluate
from ..fortyseven.common import past
from ._cover import minimum
from ._traces import move_mask


def pivots(H):
    chosen, base = [], {}
    for t, v in enumerate(H):
        z = sum((x & 1) << j for j, x in enumerate(v))
        while z:
            j = z.bit_length()
            if j not in base:
                base[j] = z
                chosen.append(t)
                break
            z ^= base[j]
    return chosen


def sign(a):
    return min(a, tuple(-u for u in a))


def visible(m, w, rows):
    """Test reset, transported labels, reversal and loss of just the timestamps."""
    trip = list(it.walk(m, rows, w))
    H = [a for _, a, _, _ in trip]
    ordered = [tuple(range(2 * m)), *[p for _, _, _, p in trip[:-1]]]
    for j, p in enumerate(ordered):
        back = list(it.walk(m, rows, w[j:] + w[:j]))
        # Inverse relative permutation on every reset label.
        for old, new in zip(trip[j:] + trip[:j], back, strict=True):
            assert move_mask(old[2], p) == new[2]
            physical = sum(1 << p[u] for u in range(2 * m) if (new[2] >> u) & 1)
            assert physical == old[2]
            assert rows[physical] == old[1]
    rev = list(it.walk(m, rows, w[::-1]))
    assert Counter(map(sign, H)) == Counter(sign(z[1]) for z in rev)
    assert [z[0] for z in rev] == [z[0] for z in reversed(trip[:-1])] + [0]
    reduced = []
    for r in (1, m, 2 * m):
        groups = [
            tuple(
                sum(col)
                for col in zip(
                    *(v for k, v in zip(w, H, strict=True) if k % r == a), strict=True
                )
            )
            for a in range(r)
            if any(k % r == a for k in w)
        ]
        reduced.append((r, len(groups), Matrix(groups).rank()))
    return trip, ordered, H, reduced


def taps(m, cap, states, trip, rows):
    for k, (p, h) in enumerate(
        zip(states, [0] + [v[0] for v in trip[:-1]], strict=True)
    ):
        for edge in range(2 * m - 1):
            q, g = next_step(p, edge, h)
            if g > cap:
                continue
            pair = tuple(
                rows[sum(1 << j for j in (r + r)[edge + 1 : edge + m + 1])]
                for r in (q, p)
            )
            yield (k, edge), pair


class Contract:
    def __init__(self, H):
        self.chosen = pivots(H)
        B = Matrix([H[k] for k in self.chosen])
        self.d = d = B.rows
        assert d == len(H[0])
        self.p = p = abs(int(B.det(method="domain-ge")))
        assert p in (1, 3)
        self.C = tuple(tuple(map(int, r)) for r in (p * B.inv()).tolist())
        assert B * Matrix(self.C) == p * Matrix.eye(d)
        self.j = next((i for i in range(d) if any(r[i] % p for r in self.C)), 0)
        self.free = {i for i in range(d) if any(r[i] % p for r in self.C)}
        self.read = cache(self.read)
        rest = [self.read(v) for i, v in enumerate(H) if i not in self.chosen]
        assert all(not x[1] for x in rest)
        self.G = [gcd(*(c[i] // p for c, _ in rest)) for i in range(d)]
        self.H = H

    def read(self, a):
        z = [0] * self.d
        for v, r in zip(a, self.C, strict=True):
            if v:
                for k, x in enumerate(r):
                    z[k] += v * x
        return tuple(z), z[self.j] % self.p

    def conditions(self, rows):
        # A condition is (coordinate, modulus, coefficient of shared residue).
        # A single nonzero value is required in each condition's column.
        z = [self.read(a)[0] for a in rows]
        cond = [(-1, self.p, 1)] if self.p > 1 else []
        roles = []
        for i, g in enumerate(self.G):
            core = []
            if self.p > 1:
                core.append(0)
            divisor = 1 if i in self.free else self.p
            base = g * self.p // divisor
            extent = base or max(2, max(abs(w[i]) // divisor for w in z))
            for q in primerange(2, extent + 1):
                if base % q == 0:
                    core.append(len(cond))
                    cond.append((i, int(q), 0))
            if self.p > 1 and i not in self.free and base % self.p == 0:
                for a in range(1, self.p):
                    core.append(len(cond))
                    cond.append((i, self.p, a))
            roles.append(sum(1 << j for j in core))
        needs = [int(self.p > 1) for _ in self.H]
        for j, k in enumerate(self.chosen):
            needs[k] = roles[j]
        return cond, needs

    def bits(self, cond, v):
        z, b = self.read(v)
        score = 0
        for t, (i, q, a) in enumerate(cond):
            x = 0 if i < 0 else z[i] if i in self.free else z[i] // self.p
            if (x + a * b) % q:
                score |= 1 << t
        return score


def package(contract, pairs):
    cond, need = contract.conditions({v for _, pair in pairs for v in pair})
    first, second, addresses = [], [], []
    for address, (a, b) in pairs:
        addresses.append(address)
        x = contract.bits(cond, a)
        first.append(x)
        second.append(x | contract.bits(cond, b))
    results = []
    for hits in (first, second):
        target = (1 << len(cond)) - 1
        plan, n = minimum(hits, target)
        costs = {}
        for z in need:
            if z not in costs:
                k, _ = minimum(hits, z)
                costs[z] = (
                    len(k) if k is not None else -1,
                    sum(x & z == z for x in hits),
                )
        local = [costs[z] for z in need]
        if plan is not None:
            extra = []
            for j in plan:
                extra.extend(pairs[j][1][: 1 if hits == first else 2])
            M = Matrix(extra)
            if extra:
                for t in range(len(need)):
                    keep = [v for k, v in enumerate(contract.H) if k != t]
                    assert hermite_normal_form(
                        Matrix(keep).col_join(M).T
                    ) == Matrix.eye(contract.d)
        results.append(
            {
                "plan": [addresses[i] for i in plan] if plan is not None else None,
                "states_or_missing": n,
                "by_loss": local,
            }
        )
    alive = (
        [addresses[i] for i, x in enumerate(first) if x & 1] if contract.p > 1 else []
    )
    return {
        "clauses": len(cond),
        "taps": len(pairs),
        "direct": results[0],
        "return": results[1],
        "odd": alive,
    }


def record(m, old):
    rows = it.setup(m)[3]
    word = old["word"]
    cap = old["dates"][0][0]
    trip, orders, H, groups = visible(m, word, rows)
    contract = Contract(H)
    assert old["dates"][0][-1] == contract.p
    assert old["edits"] == [
        [kind, j, *evaluate(m, w, rows)] for kind, j, w in edits(m, word)
    ]
    extras = list(taps(m, cap, orders, trip, rows))
    data = package(contract, extras)
    spans = [
        1 if i not in contract.chosen else contract.G[contract.chosen.index(i)]
        for i in range(len(word))
    ]
    data.update(
        m=m,
        cap=cap,
        indices=contract.chosen,
        index=contract.p,
        lost=spans,
        free=sorted(contract.free),
        timestamp=groups,
        opposite=[contract.p if m % 2 == 0 else x * contract.p for x in spans],
    )
    if contract.p == 3:
        theta = tuple(r[contract.j] % 3 for r in contract.C)
        radius, t, _ = min(
            (r, t, a) for r, t, a in it.setup(m)[4] if contract.read(a)[1]
        )
        moves = it.om.arrange(t)[2]
        assert len(moves) == radius
        data["late"] = {"theta": theta, "radius": radius, "moves": moves, "labels": t}
    return data


def run(times, inputs):
    src = past(56, "rebase")["boards"]
    return {"boards": [record(v["m"], v) for v in src]}
