"""Address decisions and restoration on explicit parity flag readings."""

from collections import Counter
from functools import cache
from itertools import permutations, product
from time import perf_counter

from ..twelve import union as u
from ..twentytwo import rdic as prev
from ..twentytwo.packing import flag, pair

CRITICAL = ((2, 15), (2, 16), (10, 4))


class Pricing:
    """Return scores in the frozen 36 by 30 orientation. Context weights are separate."""

    def __init__(self):
        loops = next(c["loops"] for c in u.charts() if c["centre"] == 3085553)
        self.n = len(loops)
        self.rows = {b: u.observe(loops, b) for b in (*u.BASES, *u.EXTRA)}
        self.pairs = tuple(permutations(u.BASES, 2))
        self.branch = tuple((h, b, len(self.rows[h])) for h, b in product(u.EXTRA[:6], u.EXTRA[6:]))
        self.keys = tuple((b, i) for b in u.BASES for i in range(len(self.rows[b])))

    @cache
    def _single(self, b, missing):
        return u.flags(u.reduce_flags([r for i, r in enumerate(self.rows[b]) if i not in missing]))

    @cache
    def _flags(self, b, missing, h, reveal, joint):
        extra = (h, reveal) if reveal is not None else (h,)
        if joint:
            rows = [r for i, r in enumerate(self.rows[b]) if i not in missing]
            rows.extend(r for k in extra for r in self.rows[k])
            return flag(u.flags(u.reduce_flags(rows)))
        fs = [self._single(b, missing), *(self._single(k, ()) for k in extra)]
        return flag([r for block in layer for r in block] for layer in zip(*fs))

    @cache
    def _column(self, i, j, left, right, joint):
        return tuple(
            pair(self._flags(i, left, h, None, joint), self._flags(j, right, h, b, joint), self.n)[
                0
            ]
            for h, b, _ in self.branch
        )

    def columns(self, drops, joint=True):
        drop = tuple(drops)
        missing = {b: tuple(sorted(k for base, k in drop if base == b)) for b in u.BASES}
        return tuple(self._column(i, j, missing[i], missing[j], joint) for i, j in self.pairs)

    def prices(self, drops, joint=True):
        return tuple(zip(*self.columns(drops, joint)))

    @cache
    def _cost(self, col):
        return sum(v * w for v, (_, _, w) in zip(col, self.branch))

    def costs(self, drops, joint=True):
        return tuple(self._cost(col) for col in self.columns(drops, joint))


def packed(p):
    data = []
    for _, rows in p.rows.items():
        data.append(str(len(rows)))
        for v in rows:
            data.append(
                " ".join(str(sum(((t >> j) & 1) << i for i, t in enumerate(v))) for j in range(3))
            )
    return "\n".join(data) + "\n"


def hit(clauses):
    # The least present-address certificate of the original winner.
    retained = []
    for m in sorted(set(clauses), key=lambda q: (q.bit_count(), q)):
        if not any(t & m == t for t in retained):
            retained.append(m)

    @cache
    def opt(left):
        if not left:
            return 0
        return min(
            (
                (1 << i) | opt(tuple(q for q in left if not q >> i & 1))
                for i in prev.indices(left[0])
            ),
            key=lambda q: (q.bit_count(), q),
        )

    chosen = opt(tuple(retained))
    return dict(positive=chosen, clauses=retained, nodes=opt.cache_info().currsize)


def requirements(rows, mode):
    # Adjacent histories differing in one bit give unconditional lower bounds.
    # Sufficiency is checked separately, including intersections of all winners.
    forced = {}
    for m, (w, price) in rows.items():
        for i in prev.indices(m):
            v, other = rows[m ^ (1 << i)]
            if not w & v if mode == 0 else w != v if mode == 1 else price != other:
                forced.setdefault(i, m)
    mask = sum(1 << i for i in forced)
    answers = {}
    for m, (w, price) in rows.items():
        q = m & mask
        if mode:
            value = price if mode == 2 else w
            if answers.setdefault(q, value) != value:
                raise ArithmeticError("insufficient key")
        else:
            answers[q] = answers.get(q, w) & w
            if not answers[q]:
                raise ArithmeticError("no common optimum")
    return dict(mask=mask, states=len(answers), forced=sorted(forced.items()))


def proofs(rows):
    import json

    from ..campaign22 import ARCHIVE

    keys = list(prev.dataset())
    engine = prev.Eliminate(list(prev.dataset().values()))
    old = json.loads((ARCHIVE / "rdic.json").read_text())["records"][1]["proofs"]
    full = (1 << 50) - 1
    price_bits = (1 << 47) - 1
    cases = []
    found = {}
    freq = Counter()

    @cache
    def check(m):
        active = full ^ m
        pivots, _ = engine.triangular(active)
        for d in (1, 2, 3):
            ok, w = engine.solve(active, pivots, d)
            if ok:
                break
        else:
            d = 4
        available = [k for k, (s, h, _) in enumerate(old) if not m & s]
        if min((old[k][1] for k in available), default=4) != d:
            raise ArithmeticError("filter mismatch")
        win = rows[m & price_bits][0]
        record = [m, d, win, available, w]
        found[m] = record
        return d, win, tuple(available)

    for L, D in product(prev.LITERAL, CRITICAL):
        l, t = keys.index(L), keys.index(D)
        base = [1 << l, (1 << l) | (1 << t), 1 << t]
        trajectory = [check(m)[:2] for m in base]
        answers = []
        for j in range(len(keys)):
            if j == t:
                continue
            m = (1 << t) | (1 << j)
            status = check(m)
            answers.append([j, *status[:2]])
            freq[status[:2]] += 1
        cases.append([l, t, trajectory, answers])
    # Can available proofs classify decisions on these same histories?
    lookup = {}
    collision = None
    for m, _, w, a, _ in found.values():
        h = lookup.setdefault(tuple(a), m)
        if not w & found[h][2] and not collision:
            collision = [h, m, a]
    return dict(
        cases=cases,
        panels=list(found.values()),
        transitions=[[*k, v] for k, v in sorted(freq.items())],
        proof_collision=collision,
    )


def run(times, inputs):
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..nine.matrix import build

    p = Pricing()
    t = perf_counter()
    with TemporaryDirectory(prefix="xxiii-digits-") as folder:
        lines = check_output(
            [build(folder, "rdic", Path(__file__).parent)], input=packed(p), text=True
        ).splitlines()
    times["search"] = perf_counter() - t
    tail = lines.pop().split()
    if tail[0] != "physical":
        raise ArithmeticError("missing bound")
    size, mask, *ledger = map(int, tail[1:])
    rows = {}
    for line in lines:
        m, w, *price = map(int, line.split())
        if w != sum(1 << i for i, x in enumerate(price) if x == min(price)):
            raise ArithmeticError("score")
        rows[m] = (w, price)
    t = perf_counter()
    levels = []
    for depth in (1, 2, 3):
        part = {m: v for m, v in rows.items() if m.bit_count() <= depth}
        fields = [requirements(part, mode) for mode in range(3)]
        ans = hit(m for m, (w, _) in part.items() if not w & 1)
        levels.append(
            dict(
                k=depth,
                histories=len(part),
                one=fields[0],
                ties=fields[1],
                all=fields[2],
                counts=sorted(Counter(w for w, _ in part.values()).items()),
                **ans,
            )
        )
    reference = [0, *[1 << i for i in range(len(p.keys))]]
    full = (1 << len(p.keys)) - 1
    keep = []
    chosen = {}
    for erasure in reference:
        missing = erasure | (full ^ mask)
        scores = p.costs([p.keys[i] for i in prev.indices(missing)])
        w = sum(1 << i for i, x in enumerate(scores) if x == min(scores))
        common = w & rows[erasure][0]
        chosen[missing] = chosen.get(missing, common) & common
        if not chosen[missing]:
            raise ArithmeticError("physical repricing")
        keep.append([erasure, w, min(scores), common])
    checks = set(reference)
    for result in levels:
        for i, m in result["one"]["forced"]:
            checks.update([m, m ^ (1 << i)])
    for m in sorted(checks):
        if list(p.costs([p.keys[i] for i in prev.indices(m)])) != rows[m][1]:
            raise ArithmeticError("reference mismatch")
    times["verify"] = perf_counter() - t
    return dict(
        addresses=p.keys,
        pairs=p.pairs,
        levels=levels,
        physical=dict(size=size, mask=mask, ledger=ledger, singles=keep),
        direct=len(checks),
        proofs=proofs(rows),
        winners=[[m, w] for m, (w, _) in sorted(rows.items())],
    )
