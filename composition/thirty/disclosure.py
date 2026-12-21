"""Early messages, support revisions, damaged late symbols and one reset delay."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product

from ..twentynine.advice import f
from ..twentynine.channels import d, h
from .common import earlier, old


def faces():
    charts, extensions, limits, _ = f.prepare()
    bank = f.precompute("low", charts, extensions, limits)
    keys, dom, rows, gates = f.instance(bank, "global", 14)
    lookup = {k: i for i, k in enumerate(keys)}
    fixed = {i: int(k == 80) for (_, k), i in gates.items()}
    tab = [
        (p, lookup["p", *p, 0], lookup["p", *p, 1], charts[p][0])
        for p in bank[2]
        if ("p", *p, 1) in lookup
    ]
    out = []
    for rev in (0, 1):
        for cap in range(15):
            eq = []
            for p, x, y, V in tab:
                rel = tuple(
                    sum(
                        1 << j
                        for j, v in enumerate(V)
                        if (u ^ v).bit_count() <= (14 if p == (108, 161) else 0)
                        and ((u & ~v) if rev else (v & ~u)).bit_count() <= cap
                    )
                    for u in V
                )
                eq.append((x, y, -1, 0, rel))
            sol, n = f.csp(dom, rows + eq, fixed)
            if sol:
                break
        assert sol
        out.append(
            [
                rev,
                cap,
                [[p, V[sol[x]], V[sol[y]]] for p, x, y, V in tab if sol[x] != sol[y]],
                bytes(sol).hex(),
            ]
        )
    return out


def incidence():
    table = old("advice")["shared"]
    out = []
    for i in range(3):
        for a, b in product(sorted(table), repeat=2):
            costs = []
            for x, y in zip(table[a], table[b], strict=True):
                assert x[:2] == y[:2]
                opts = [(t[-1][i][0] + j, j) for j, t in enumerate((x, y)) if t[-1][i]]
                if not opts:
                    break
                costs.append([*min(opts), *x[:2]])
            else:
                out.append(
                    [
                        i,
                        a,
                        b,
                        sum(z * n for z, j, k, n in costs),
                        sum(j * n for z, j, k, n in costs),
                        [k for z, j, k, n in costs if j],
                    ]
                )
    return out


def harmonics():
    panel = h.get("harmonics", h.XXVI)["wire"]
    weights = Counter(x[0] for x in panel["rows"])
    lo = h.lattice(6)[0]
    totals = Counter()
    witness = {}
    for k, group in enumerate(panel["groups"]):
        f = set(group)
        ans = {m: h.menu(m, f, lo) for m in f}
        fut = {m: tuple(ans.get(m | x) for x in lo[1:]) for m in f}
        for z, options in h.arrivals(6, ans).items():
            if len(options) == 1:
                totals[0, 1] += weights[k]
                totals[1, 1] += weights[k]
                continue
            sets = defaultdict(dict)
            for m, a in options:
                assert a not in sets[ans[m]] or sets[ans[m]][a] == fut[m]
                sets[ans[m]][a] = fut[m]
            for a, g in sets.items():
                if len(g) == 1:
                    totals[0, 1] += weights[k]
                    totals[1, 1] += weights[k]
                    for label in (0, 1):
                        witness.setdefault((label, 1), [k, z, a, sorted(g)])
                    continue
                for late in [0, 1]:
                    n = (
                        max(len(set(v)) for v in zip(*g.values()))
                        if late
                        else len(set(g.values()))
                    )
                    totals[late, n] += weights[k]
                    if (late, n) not in witness:
                        witness[late, n] = [k, z, a, sorted(g)]
    return [[*key, v, witness[key]] for key, v in sorted(totals.items())]


def codes():
    out = []
    for q, k in product([2, 3, 4], range(1, 5)):
        for n in range(6):

            def extend(ws, options):
                if len(ws) == k:
                    return ws
                for j, a in enumerate(options):
                    if v := extend(
                        ws + [a],
                        [
                            b
                            for b in options[j + 1 :]
                            if sum(x != y for x, y in zip(a, b)) >= 3
                        ],
                    ):
                        return v

            # Any code can be translated to contain zero.
            w = extend(
                [(0,) * n],
                [
                    a
                    for a in product(range(q), repeat=n)
                    if sum(bool(x) for x in a) >= 3
                ],
            )
            if w:
                break
        assert w
        out.append([q, k, n, w])
    return out


def dispatch():
    tab = earlier("dispatch")
    cells = d.get("dispatch", d.XXIV)["cells"]
    widths = {r["bit"]: r["width"] for r in old("fold")}

    @cache
    def depth(edits):
        return (len(d.groups([[v[t] for t in edits] for v in cells])) - 1).bit_length()

    cases = [
        (t, [x] + [x | 1 << j for j in range(9)])
        for x, _, t, *other in d.get("dispatch", d.XXVI)["rows"]
        if t != other[-1]
    ]
    out = []
    for demand, size, count, policies in tab["results"]:
        allowed = [
            m
            for m in range(1, 1024)
            if all(
                depth(tuple(sorted({x for i, x in enumerate(opts) if m >> i & 1}))) <= t
                for t, opts in cases
                if not demand or t == demand
            )
        ]
        assert d.partitions(set(allowed), 10)[:2] == (size, count)

        # One silent hold before the reset. A mixed value must keep the
        # table's current output alive during that hold. A standalone
        # empty symbol only needs an intersection cover of current masks.
        @cache
        def choose(m, k, w):
            if not m:
                return (0, ()) if not k else (10**6, ())
            if k <= 0:
                return (10**6, ())
            z = (10**6, ())
            for a in allowed:
                if a & m != a or not a & m & -m:
                    continue
                h = a >> 1
                cost = hold if not h else widths[h] if h.bit_count() == 1 else 512
                if cost > w:
                    continue
                t, v = choose(m ^ a, k - 1, w)
                z = min(z, (cost * a.bit_count() + t, (a, *v)))
            return z

        # Intersect response classes directly. A deleted subset stays
        # dominated after every subsequent intersection.
        menu = [(1 << 512) - 1]
        for col in cells:
            groups = [
                sum(1 << i for i, v in enumerate(col) if v >> j & 1) for j in range(250)
            ]
            nxt = []
            for x in sorted(
                {a & b for a in menu for b in groups}, key=lambda z: (-z.bit_count(), z)
            ):
                if x and all(x & ~y for y in nxt):
                    nxt.append(x)
            menu = nxt
        from ..twentyfive.fold import cover

        hold = len(cover([[j for j in range(512) if g >> j & 1] for g in menu])[0])
        for k, *_ in policies:
            for w in sorted({hold, *widths.values(), 512}):
                t, v = choose(1023, k, w)
                if t < 10**6:
                    break
            out.append([demand, k, w, t, v, hold])
    return out


def run(times, inputs):
    return dict(
        faces=faces(),
        incidence=incidence(),
        harmonics=harmonics(),
        codes=codes(),
        dispatch=dispatch(),
    )
