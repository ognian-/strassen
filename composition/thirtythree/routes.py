"""Refine physical addresses and solve the common-prefix comparison."""

from functools import cache
from ..thirtytwo.routes import p, earlier, e, alternate
from .common import get


def channel(side):
    frames = p.old.catalog()[side, 2]
    root = frames[0]["root"]
    edges = [v for u, v in frames[0]["charges"] if u == root]
    mirror = earlier("paths")["mirror"]
    pairs = []
    for i in range(6):
        for j in range(i):
            if frames[i]["labels"] == frames[j]["labels"] and not set(
                frames[i]["goals"]
            ) & set(frames[j]["goals"]):
                pairs.append([i, j])

    @cache
    def quote(mask, v, branch=63):
        parts = (mask, 63 ^ mask)
        # One physical bit and one first-step reading. The six-element
        # physical address is independent of the instrument permutation.
        choices = {}
        for perm in (tuple(range(6)), tuple(mirror)):
            for cut, (count, info) in p.readings(side, (root, v), perm).items():
                groups = tuple(
                    sorted(x & y for x in cut for y in parts if x & y & branch)
                )
                choices[perm, groups] = info
        paid = p.old.plus((2,) * 6, p.meter(frames, (root, v)))
        return [
            (
                max(
                    p.continuation(side, n, h, v, paid)[1][0]
                    for h in g
                    for n in p.HORIZONS
                ),
                g,
                perm,
                k,
            )
            for (perm, g), k in choices.items()
        ]

    rows = []
    for mask in range(1, 64, 2):
        tests = []
        for v in edges:
            opts = quote(mask, v)
            tests.append([*min(opts), v])
        rows.append([mask, min(tests)])
    early = []
    bit_only = []
    for mask in range(1, 63, 2):
        opts = []
        for g in (mask, 63 ^ mask):
            opts.append(
                min(
                    (
                        max(
                            p.continuation(
                                side,
                                n,
                                g,
                                v,
                                p.old.plus(p.UNIT, p.meter(frames, (root, v))),
                            )[1][0]
                            for n in p.HORIZONS
                        ),
                        v,
                    )
                    for v in edges
                )
            )
        bit_only.append([mask, opts])
        new = [
            min([*min(quote(mask, v, g)), v] for v in edges) for g in (mask, 63 ^ mask)
        ]
        early.append([mask, new])
    return dict(pairs=pairs, late=rows, early=early, bit_only=bit_only)


@cache
def extend(case, path, metric, tag, index):
    from collections import defaultdict

    adj = defaultdict(dict)
    for i, j, c in e.edges(case):
        adj[i][j] = c[metric]
    out = {}
    g = e.graph(case)
    # Close under changes to the first two internal vertices. Keep
    # every old one-change suffix and track one best route per prefix.
    seen = set(alternate(case, path, metric, tag, index))
    queue = sorted(seen)
    for w in queue:
        out.setdefault(w[:3], w)
        for i in (1, 2):
            a, b, c = w[i - 1 : i + 2]
            for j in sorted(adj[a]):
                if j in (path[0], b) or c not in adj[j]:
                    continue
                if adj[a][b] + adj[b][c] != adj[a][j] + adj[j][c]:
                    continue
                t = w[:i] + (j,) + w[i + 1 :]
                if t in seen or case[3] not in t:
                    continue
                obs = e.old.reading(tag, e.old.spelling(g, t, case[2]))
                if e.old.selections(obs)[index]:
                    seen.add(t)
                    queue.append(t)
    return list(out.values())


def journey():
    rows = earlier("exchange")["rows"]
    out = []
    for tag in ("late1", "late2"):
        for metric in range(3):
            # One preselected route to the designated goal per reply. All
            # six placements have a physical fee, even on untrained routes.
            policies = []
            for cut in range(1, 64, 2):
                if not all((cut & h).bit_count() == 1 for h in (12, 18, 33)):
                    continue
                arms = []
                for bit in (cut, 63 ^ cut):
                    offers = []
                    for row in rows:
                        case = tuple(row["case"])
                        if not bit >> case[1] & 1:
                            continue
                        series = row["targets"][tag][metric]
                        e.verify(case, tag, metric, series)
                        for index, record in enumerate(series[:2]):
                            if not record:
                                continue
                            fee = record[0] - row["base"][metric]
                            assert list(e.travel(case, record[4])) == record[5]
                            for path in extend(
                                case, tuple(record[4]), metric, tag, index
                            ):
                                offers.append([fee, e.travel(case, path), case, path])
                    arms.append(offers)

                def index(arm):
                    by = {}
                    for r in arm:
                        key = r[-1][:3]
                        by[key] = min(by.get(key, r), r)
                    return by

                A, B = map(index, arms)
                for key in sorted(A.keys() & B.keys()):
                    u, v = A[key], B[key]
                    policies.append(
                        [
                            max(u[0], v[0]),
                            u[0] + v[0],
                            sum(a[1][1] for a in (u, v)),
                            cut,
                            [u, v],
                        ]
                    )
            ctrl = next(
                t
                for x, y, n, z, t in get("routes")["exchange"]
                if (x, y, n) == (tag, metric, 2)
            )
            assert min(policies)[:2] <= ctrl[:2]
            out.append([tag, metric, ctrl[:2], min(policies)])
    return out


def run(times, inputs):
    return dict(channels=[channel(s) for s in (0, 1)], exchange=journey())
