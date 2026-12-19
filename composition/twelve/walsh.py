"""Different Walsh schedules before and after the sum/difference interface."""

import json
from collections import Counter
from functools import lru_cache
from time import perf_counter

from ..eleven.walsh import ARCHIVE, Program, core, boundaries
from ..geometry import indices


def signed(v):
    sign = 1 if next(x for x in v if x) > 0 else -1
    return sign, tuple(sign * x for x in v)


class Arm:
    """Wire labels use twice their coefficient vector. No normalization by scale."""

    def __init__(self, p):
        v = [tuple(2 * int(i == j) for i in range(8)) for j in range(8)]
        cones = [0] * 8

        def read(j):
            return v[j - 1] if j > 0 else tuple(-x for x in v[-j - 1])

        for k, (a, b, scale) in enumerate(p.ops):
            if scale:
                if scale != -1 or any(x % 2 for x in read(a)):
                    raise ArithmeticError("scale")
                w = tuple(x // 2 for x in read(a))
            else:
                w = tuple(x + y for x, y in zip(read(a), read(b)))
            v.append(w)
            cones.append((1 << k) | cones[abs(a) - 1] | (cones[abs(b) - 1] if b else 0))
        self.wire = [signed(w) for w in v]
        self.address = {w: j for j, (_, w) in enumerate(self.wire)}
        if len(self.address) != len(v):
            raise ArithmeticError("duplicate form")
        self.deps = {w: cones[j] for w, j in self.address.items()}
        self.p = p

    def request(self, forms):
        m = 0
        for v in forms:
            m |= self.deps[v]
        return m


def library():
    arms = []
    for group in json.loads((ARCHIVE / "trees.json").read_text()):
        for s in group["schedules"]:
            p = Program(8)
            p.outputs = core(p, group["shape"], range(1, 9), s["order"], s["center"], s["moves"])
            p.ledger()
            arms.append(Arm(p))
    return arms


def tail(a, early, cross):
    return len(a.p.ops) - (early.bit_count() - 8) + cross.bit_count()


def interface(a, cross):
    return tuple(a.wire[j][1] for j in indices(cross))


def emit(dst, arm, env, mask):
    def read(q):
        return env[abs(q) - 1] * (1 if q > 0 else -1)

    for k in indices(mask):
        a, b, d = arm.p.ops[k]
        env[8 + k] = dst.scale(read(a), d) if d else dst.add(read(a), read(b))


def compose(lib, plans, raw):
    q = Program(16)
    need = {v for i, e, c in plans for v in interface(lib[i], c)}
    inputs = []
    required = []
    for side, i in enumerate(raw):
        arm = lib[i]
        env = {k: 8 * side + k + 1 for k in range(8)}
        mask = arm.request(need)
        emit(q, arm, env, mask)
        required.append(mask)
        inputs.append({v: env[arm.address[v]] * arm.wire[arm.address[v]][0] for v in need})
    outputs = []
    for sign, (i, e, c) in zip((1, -1), plans, strict=True):
        arm = lib[i]
        env = {}
        for j in indices(c):
            d, v = arm.wire[j]
            env[j] = d * q.add(inputs[0][v], sign * inputs[1][v])
        emit(q, arm, env, ((1 << len(arm.p.ops)) - 1) & ~(e >> 8))
        outputs.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(x, 1) for x in outputs]
    q.check()
    ledger = q.ledger()
    price = sum(tail(lib[i], e, c) for i, e, c in plans) + sum(m.bit_count() for m in required)
    if len(q.ops) != price + 16:
        raise ArithmeticError("price")
    return dict(
        plans=plans,
        raw=raw,
        required=required,
        price=price,
        ops=q.ops,
        outputs=q.outputs,
        ledger=ledger,
    )


def run(times, inputs):
    lib = library()
    contain = Counter()
    for i, arm in enumerate(lib):
        for v in arm.address:
            contain[v] |= 1 << i

    def producers(forms):
        mask = (1 << len(lib)) - 1
        for v in forms:
            mask &= contain[v]
        for j in indices(mask):
            yield lib[j].request(forms).bit_count(), j

    hist = Counter()
    size = 0
    improvements = Counter()
    candidates = []
    example = None
    start = perf_counter()
    for i, arm in enumerate(lib):
        for e, c in boundaries(arm.p):
            forms = interface(arm, c)
            costs = list(producers(forms))
            size += len(costs)
            cost, j = min(costs)
            lb = tail(arm, e, c) + cost
            hist[lb] += 1
            if cost < e.bit_count() - 8:
                improvements[e.bit_count() - 8 - cost] += 1
                candidate = (lb, (i, e, c), j)
                if example is None or candidate < example:
                    example = candidate
            if lb <= 30:
                candidates.append((lb, i, e, c))
    times["individual"] = perf_counter() - start
    # Every mixed pair is bounded by the sum of its individual costs.
    # Enumerate even equality at 57, including raw programs differing in
    # the forms they really compute. The all-input boundary achieves 57
    # with distinct suffixes. Widen if the individual bound drops below 27.
    if min(hist) < 27:
        raise ArithmeticError("extend frontier")
    candidates.sort()
    best = {}
    checked = 0

    def offer(key, value, a, b, r, s):
        x = (value, (a, b), (r, s))
        if key not in best or x < best[key]:
            best[key] = x

    start = perf_counter()

    @lru_cache(None)
    def live(i, e, c):
        arm = lib[i]
        mask = ((1 << len(arm.p.ops)) - 1) & ~(e >> 8)
        return frozenset(interface(arm, c)), frozenset(arm.wire[8 + h][1] for h in indices(mask))

    for k, (x, *p) in enumerate(candidates):
        if 2 * x > 57:
            break
        for y, *q in candidates[k:]:
            if x + y > 57:
                break
            checked += 1
            pi, e, c = p
            qi, d, f = q
            forms = set(interface(lib[pi], c)) | set(interface(lib[qi], f))
            costs = sorted(producers(forms))
            if not costs:
                continue
            val = tail(lib[pi], e, c) + tail(lib[qi], d, f)
            m, j = costs[0]
            offer("all", val + 2 * m, p, q, j, j)
            if pi != qi:
                offer("distinct_suffix", val + 2 * m, p, q, j, j)
            left, right = live(*p), live(*q)
            if left[0] != right[0]:
                offer("different_boundary", val + 2 * m, p, q, j, j)
            if left[1] != right[1]:
                offer("distinct_live_suffix", val + 2 * m, p, q, j, j)

            def active(i):
                return {lib[i].wire[8 + h][1] for h in indices(lib[i].request(forms))}

            ref = active(j)
            if ref:
                for n, i in costs[1:]:
                    if active(i) != ref:
                        offer("different_raw", val + m + n, p, q, j, i)
                        break
    times["pairs"] = perf_counter() - start
    circuits = {}
    for mode, (price, plans, raw) in best.items():
        circuits[mode] = compose(lib, plans, raw)
        if price != circuits[mode]["price"]:
            raise ArithmeticError("mixed")
    if example:
        _, p, j = example
        circuits["cheaper_prefix"] = compose(lib, [p, p], [j, j])
    return dict(
        schedules=len(lib),
        boundaries=sum(hist.values()),
        eligible=size,
        individual=hist,
        saved=improvements,
        frontier=checked,
        circuits=circuits,
    )
