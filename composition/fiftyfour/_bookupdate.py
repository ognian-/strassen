"""Exact interval optimizers and compensating changes at fixed directory capacity."""

from dataclasses import dataclass


def reward(left, here, right, active):
    if here:
        return 3, 4
    if left or right:
        return 1, 0
    return (2, 2) if active else (0, 0)


def optimize(C, loads=False, force=None):
    """Sweep by finalizing x when the decision at x+1 is known.
    In load mode retain one maximizer per capacity. Otherwise retain all ties.
    """
    base = C[0] - 1
    sites = set(C)
    states = {(0, 0, 0): (0, [0])}
    for x in range(base, C[-1] + 2):
        nxt = {}
        choices = (1,) if x + 1 == force else (0, 1) if x + 1 in sites else (0,)
        for (a, b, s), (u, plans) in states.items():
            for c in choices:
                g, cap = reward(a, b, c, x in sites)
                v = u + 6 * g - 5 * cap
                key = b, c, s + cap if loads else 0
                t, previous = nxt.get(key, (None, []))
                if t is not None and (t > v or (loads and t == v)):
                    continue
                add = c << (x + 1 - base)
                if v != t:
                    previous = []
                previous.extend(z | add for z in plans)
                nxt[key] = v, previous
        states = nxt
    if loads:
        return {s: (u, plans[0]) for (_, _, s), (u, plans) in sorted(states.items())}
    return states[0, 0, 0]


def flags(x):
    while x:
        bit = x & -x
        yield bit.bit_length() - 1
        x ^= bit


def union(z):
    return z | (z << 1) | (z >> 1)


@dataclass
class Group:
    sites: list
    start: int
    score: int
    load: int
    plans: list
    active: int
    short: int
    long: int
    hit: int

    @classmethod
    def make(cls, C):
        start = C[0] - 1
        active = sum(1 << (x - start) for x in C)
        score, plans = optimize(C)
        short = long = hit = 0
        loads = set()
        for z in plans:
            J = union(z)
            d = active & ~J
            short |= z
            long |= d
            hit |= J
            s = 4 * z.bit_count() + 2 * d.bit_count()
            g = 2 * z.bit_count() + J.bit_count() + 2 * d.bit_count()
            assert 6 * g - 5 * s == score
            loads.add(s)
        (load,) = loads
        return cls(C, start, score, load, plans, active, short, long, hit)

    def coordinates(self, z):
        return [self.start + j for j in flags(z)]

    def lengths(self, z):
        return {
            **dict.fromkeys(self.coordinates(z), 12),
            **dict.fromkeys(self.coordinates(self.active & ~union(z)), 13),
        }

    def frontier(self, force=None):
        # A gain of two bits at an active request can beat a previous optimum
        # only for a prior loss of one bit. Higher local deficits cannot help.
        table = optimize(self.sites, True, force)
        return {
            s - self.load: (
                self.score - v,
                ((self.sites[0], z),) if force is not None or s != self.load else (),
            )
            for s, (v, z) in table.items()
            if v >= self.score - 6
        }

    def obligations(self, z):
        # Bits where this directory fails to achieve the maximum among old ties.
        # Requests at which every old tie fails are handled separately.
        J = union(z)
        return (
            (self.short & ~z)
            | ((self.long & ~self.short) & J)
            | ((self.hit & ~self.active) & ~J)
        )


ZERO = {0: (0, ())}


def combine(a, b):
    def key(candidate):
        loss, patch = candidate
        return loss, len(patch), patch

    out = {}
    for i, (l, p) in a.items():
        for j, (r, q) in b.items():
            if l + r <= 6:
                proposal = (l + r, p + q)
                if i + j not in out or key(proposal) < key(out[i + j]):
                    out[i + j] = proposal
    return out


def failures(groups):
    frontier = [C.frontier() for C in groups]
    suffix = [ZERO]
    for table in reversed(frontier):
        suffix.append(combine(table, suffix[-1]))
    before = ZERO
    out = {}
    for i, C in enumerate(groups):
        # Active, never short, and in the radius-one union under every optimum.
        remaining = C.active & ~(C.short | C.long)
        if remaining:
            others = combine(before, suffix[-i - 2])
            for x in C.coordinates(remaining):
                compensation = combine(C.frontier(x), others)
                if 0 in compensation:
                    loss, changes = compensation[0]
                    assert loss == 6
                    out[x] = dict(changes)
        before = combine(before, frontier[i])
    return out


def greedy(C, miss):
    # Scan ties in the sweep order. The independent lower certificate
    # checks every pair of members of a conflict clique.
    remaining = (1 << (C.sites[-1] + 2 - C.start)) - 1
    chosen = []
    while remaining:
        i = min(range(len(miss)), key=lambda i: (remaining & miss[i]).bit_count())
        assert remaining != remaining & miss[i]
        chosen.append(i)
        remaining &= miss[i]
    return chosen


def column_masks(miss):
    req = 0
    for z in miss:
        req |= z
    cols = {j: bytearray((len(miss) + 7) // 8) for j in flags(req)}
    for t, z in enumerate(miss):
        for j in flags(z):
            cols[j][t // 8] |= 1 << (t % 8)
    full = (1 << len(miss)) - 1
    return {i: full ^ int.from_bytes(v, "little") for i, v in cols.items()}


def maximal_count(cols, miss):
    """Count maximal simultaneous obligations. For large groups certify that
    pairwise compatibility suffices by checking every maximal graph clique.
    """
    if len(miss) <= 3:
        # A maximal answer is a minimal set of failures under inclusion.
        return sum(not any(v != w and v & w == v for v in miss) for w in miss)
    sets = list(cols.values())
    adj = [
        sum(1 << j for j, b in enumerate(sets) if i != j and a & b)
        for i, a in enumerate(sets)
    ]

    def visit(candidates, excluded, common):
        if not candidates:
            if excluded:
                return 0
            assert common
            return 1
        pivot = max(
            flags(candidates | excluded),
            key=lambda v: (candidates & adj[v]).bit_count(),
        )
        count = 0
        for v in flags(candidates & ~adj[pivot]):
            count += visit(candidates & adj[v], excluded & adj[v], common & sets[v])
            candidates ^= 1 << v
            excluded |= 1 << v
        return count

    return visit((1 << len(sets)) - 1, 0, -1)
