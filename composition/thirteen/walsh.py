"""One new raw interface form, reusable by the two Walsh suffixes."""

from collections import Counter, defaultdict
from copy import deepcopy
from ..twelve import walsh as x
from ..geometry import indices


def augment(arm, needed):
    # All one-gate ways of supplying a previously absent interface value.
    options = defaultdict(list)

    def offer(w, a, b, d):
        if not any(w):
            return
        v = x.signed(w)[1]
        if v not in needed or v in arm.address:
            return
        deps = arm.deps[arm.wire[abs(a) - 1][1]]
        if b:
            deps |= arm.deps[arm.wire[abs(b) - 1][1]]
        options[v].append((deps, (a, b, d)))

    for i, (p, u) in enumerate(arm.wire, 1):
        a = p * i
        if all(z % 2 == 0 for z in u):
            offer(tuple(z // 2 for z in u), a, 0, -1)
        offer(tuple(z * 2 for z in u), a, a, 0)
        for j, (q, v) in enumerate(arm.wire[: i - 1], 1):
            for sign in (-1, 1):
                offer(tuple(y + sign * z for y, z in zip(u, v)), a, sign * q * j, 0)
    return options


def run(times, inputs):
    lib = x.library()
    present = Counter()
    for i, arm in enumerate(lib):
        for v in arm.address:
            present[v] |= 1 << i
    more = [augment(arm, present) for arm in lib]
    reach = Counter()
    for i, a in enumerate(more):
        for v in a:
            reach[v] |= 1 << i
    known = (1 << len(lib)) - 1
    counts = Counter()
    best = None
    useful = None
    # For any pair, charge one raw prefix to each suffix. A pair
    # beating 56 needs a single priced side at 27 or less.
    for i, arm in enumerate(lib):
        for e, c in x.boundaries(arm.p):
            counts["boundaries"] += 1
            base = x.tail(arm, e, c)
            needs = x.interface(arm, c)
            if base + sum(v not in lib[0].deps or lib[0].deps[v] != 0 for v in needs) > 30:
                continue
            counts["frontier"] += 1
            full = known
            extra = 0
            for v in needs:
                extra = (extra & present[v]) | (full & reach[v])
                full &= present[v]
            regular, j = min((lib[h].request(needs).bit_count(), h) for h in indices(full))
            counts["eligible"] += extra.bit_count()
            for h in indices(extra):
                part = lib[h]
                v = next(v for v in needs if v not in part.address)
                paid = part.request(w for w in needs if w != v)
                cost, op = min(((paid | m).bit_count() + 1, op) for m, op in more[h][v])
                trial = (base + cost, base + regular, (i, e, c), h, j, op)
                if best is None or trial < best:
                    best = trial
                if cost < regular:
                    counts["improved"] += 1
                    if useful is None or trial < useful:
                        useful = trial
    if best[0] > 30 or best[0] < 28:
        raise ArithmeticError(("widen search", best))

    def check(row):
        if not row:
            return None
        a, b, p, h, j, op = row
        raw = deepcopy(lib[h].p)
        raw.ops.append(op)
        q = x.compose(lib + [x.Arm(raw)], [p, p], [len(lib), j])
        if q["price"] != a + b or not q["required"][0] >> (len(raw.ops) - 1):
            raise ArithmeticError("unused addition")
        return dict(trial=row, circuit=q)

    return dict(
        counts=counts,
        forms=len(reach),
        rules=sum(len(r) for a in more for r in a.values()),
        best=check(best),
        useful=check(useful),
    )
