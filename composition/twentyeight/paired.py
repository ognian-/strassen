"""Charge physical writes and code length separately on each frame."""

from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twentyfive.paired import inverse, lift, rank3, solve
from .common import HERE, XXIII, XXV, XXVI, get


def run(times, inputs):
    panel = get("paired", XXV)
    prev = iter(get("paired", XXVI))
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "selector", HERE)
        for k, records in get("lifts", XXIII)["cuts"].items():
            valid = [t["best"] for t in records if t["best"]]
            for i, (t, (strict, old)) in enumerate(zip(valid, panel[k], strict=True)):
                P, F = t["projection"], t["frames"]
                if "blocked" in strict:
                    assert solve(P, F, True) == strict
                source = [[[(x & y).bit_count() for y in B] for x in P] for B in F]
                ranks = list(map(rank3, source))
                assert ranks == old["ranks"]
                opts = []
                for j in range(17):
                    for y in range(64):
                        mask = sum((u[j] >> y & 1) << h for h, u in enumerate(F))
                        val = sum((x >> y & 1) << a for a, x in enumerate(P))
                        if mask and val:
                            opts.append((j, y, mask, val))
                row = next(prev)
                assert row["id"] == [k, i]
                minimum = min((w + len(z), z) for cap, w, _, z, _ in row["frontier"])
                low = sum(17 - v for v in ranks) + 17 - min(ranks)
                data = [minimum[0], low]
                for a in source:
                    for col in zip(*a):
                        for b in (1, 2):
                            data.append(
                                sum((v % 3 == b) << h for h, v in enumerate(col))
                            )
                data.extend([len(opts), *(x for t in opts for x in t)])
                txt = check_output([exe], input=" ".join(map(str, data)), text=True)

                binary = [lift(a)[0] for a in source]

                def verify(edits):
                    det = []
                    for h, (a, f) in enumerate(zip(source, F)):
                        z = [row[:] for row in a]
                        for j, y, m, e in edits:
                            assert (
                                m
                                and m
                                & sum(
                                    (u[j] >> y & 1) << frame
                                    for frame, u in enumerate(F)
                                )
                                == m
                            )
                            if m >> h & 1:
                                for row, x in zip(z, P):
                                    row[j] += 256 * e * (x >> y & 1)
                        u, g = inverse(z, 256 * 81)
                        assert [[v % 256 for v in r] for r in g] == binary[h]
                        det.append(u)
                    return det

                frontier = [[[], minimum[0], minimum[1], verify(minimum[1])]]
                work = []
                for line in txt.splitlines():
                    sel, bill, steps, n, *tail = map(int, line.split())
                    work.append([sel, bill, steps])
                    if not n:
                        continue
                    ed = list(zip(*[iter(tail)] * 5))
                    assert (
                        len(ed) == n
                        and sum(m != full for _, _, m, _, full in ed) == sel
                    )
                    assert bill == n + sum(m.bit_count() for _, _, m, _, _ in ed)
                    assert all(
                        full == sum(((v[j] >> q) & 1) << h for h, v in enumerate(F))
                        for j, q, m, sign, full in ed
                    )
                    edits = [list(t[:4]) for t in ed]
                    frontier.append(
                        [
                            [m for j, q, m, e, f in ed if m != f],
                            bill,
                            edits,
                            verify(edits),
                        ]
                    )
                out.append(dict(id=[k, i], lower=low, prices=frontier, work=work))
    assert not list(prev)
    return optimize(out)


def optimize(out):
    old = get("paired")
    menus = []
    for row, prior in zip(out, old, strict=True):
        assert min(t[1] for t in row["prices"]) == prior["prices"][-1][1]
        scores = {}
        for i, (masks, bill, *_) in enumerate(row["prices"]):
            scores.setdefault((frozenset(masks), len(masks), bill), i)
        menus.append(
            [
                (m, h, b, i)
                for (m, h, b), i in scores.items()
                if not any(
                    n <= m and g <= h and c <= b and j != i
                    for (n, g, c), j in scores.items()
                )
            ]
        )
    # Substitute one physical mask consistently across every menu. Only
    # keep a substitution if each affected option has a certified fallback.
    substitutions = []
    while True:
        masks = sorted({x for t in menus for a, *_ in t for x in a})

        def subs():
            for i in masks:
                affected = [(t, a, h, b) for t in menus for a, h, b, _ in t if i in a]
                for j in masks:
                    if i == j:
                        continue
                    if all(
                        any(
                            v <= ((a - {i}) | {j}) and g <= h and c <= b
                            for v, g, c, _ in t
                        )
                        for t, a, h, b in affected
                    ):
                        yield i, j

        replacement = next(subs(), None)
        if not replacement:
            break
        substitutions.append(replacement)
        i, j = replacement
        menus = [[q for q in t if i not in q[0]] for t in menus]
    order = sorted(range(len(out)), key=lambda i: -len(menus[i]))
    sizes = []
    bank = {(0, 0, frozenset()): (0, ())}
    for pos, k in enumerate(order):
        future = {m for j in order[pos + 1 :] for masks, *_ in menus[j] for m in masks}
        nxt = {}
        for (n, h, active), (base, path) in bank.items():
            for masks, fee, bill, i in menus[k]:
                buy = active | masks
                key = n + len(buy) - len(active), h + fee, buy & future
                val = base + bill, path + (i,)
                if key not in nxt or val < nxt[key]:
                    nxt[key] = val
        bank = nxt
        sizes.append(len(bank))
    best = []
    for (a, b, active), (c, path) in bank.items():
        assert not active
        if not any(
            x <= a and y <= b and d <= c and (x, y) != (a, b)
            for (x, y, _), (d, _) in bank.items()
        ):
            best.append([a, b, c, [i for k, i in sorted(zip(order, path))]])
    return dict(
        cuts=out,
        substitutions=substitutions,
        masks=sorted({x for t in menus for a, *_ in t for x in a}),
        frontier=sorted(best),
        states=sizes,
        order=order,
    )
