"""Price all trimmed trees using pair lower bounds and explicit upper witnesses."""

from collections import defaultdict, Counter
from itertools import product, combinations
from tempfile import TemporaryDirectory
from subprocess import check_output, Popen, run as command
from time import perf_counter
from ..nine.matrix import build
from ..twentyfive.rotations import loads, keys
from ..twentythree.targets import compile_path
from .common import get, XXIII, XXIV, HERE


def path(v, g):
    seen = {0}
    steps = []
    q = [0]
    for x in q:
        for m in g:
            if x & m in (0, m):
                y = min(x ^ m, 65535 ^ x ^ m)
                if y in v and y not in seen:
                    steps.append([x, y, m])
                    seen.add(y)
                    q.append(y)
    if len(seen) == len(v):
        return steps


def candidates(f, bases, k):
    # Generate every union of size k+1 (omitting the root) with at
    # least two different minimum sets by deleting one vertex in each.
    links = defaultdict(list)
    for i, (_, a) in enumerate(bases):
        for x in a - {0, f["p"], f["q"], f["z"]}:
            links[a - {x}].append(i)
    choices = defaultdict(set)
    for ids in links.values():
        for i, j in combinations(ids, 2):
            v = bases[i][1] | bases[j][1]
            choices[v].update((i, j))
    # A single repeated minimum cannot occur at three corners.
    assert all(m.bit_count() <= 2 for m, _ in bases)

    def score(p):
        return [
            sum(len(t - s) for s, t in zip(p, p[1:])),
            sum(len(t - p[i - 1]) for i, t in enumerate(p)),
        ]

    stats = Counter()
    witness = {}
    for v, ids in choices.items():
        tab = [[i for i in sorted(ids) if bases[i][0] >> j & 1] for j in range(4)]
        extra = sum(not t for t in tab)
        if extra > 1:
            continue
        if extra:
            j = tab.index([])
            if not path(v, f["graphs"][j]):
                continue
            tab[j] = [-1]
        for perm in product(*tab):
            vs = [v if i < 0 else bases[i][1] for i in perm]
            cold, cyc = score(vs)
            key = extra, int(perm[0] < 0) + cold, cyc
            stats[key] += 1
            witness.setdefault(key, [path(x, g) for x, g in zip(vs, f["graphs"])])
    return stats, witness


def single(f, bases):
    # One cyclic load requires a single common minimum set, augmented
    # by the same extra vertex over a single interval.
    best = None
    for m, v in bases:
        if m not in (3, 6, 9, 12):
            continue
        i, j = [x for x in range(4) if not m >> x & 1]
        a, b = f["graphs"][i], f["graphs"][j]

        def possible(g):
            return {
                min(x ^ u, x ^ u ^ 65535) for x in v for u in g if x & u in (0, u)
            } - v

        for x in sorted(possible(a) & possible(b)):
            w = v | {x}
            if path(w, a) and path(w, b):
                return [
                    path(v if m >> j & 1 else w, g) for j, g in enumerate(f["graphs"])
                ]
    return best


def price(f, bases, rows, count, old):
    k = f["subsets"][0][1]
    stats, ws = candidates(f, bases, k)
    singleload = single(f, bases)
    assert singleload
    common = [f["subsets"][-1][2]] * 4
    proofs = []
    for mode in range(2):
        groups = Counter(
            (r[0], *r[1 + 4 * mode : 5 + 4 * mode], *r[9 + 4 * mode : 13 + 4 * mode])
            for r in rows
        )
        # Each minimum corner has to coexist with all three other requests.
        bounds = []
        for mask in range(15):
            lower = max(
                min(
                    max(a[1 + j + 4 * (mask >> j & 1)] for j in range(4))
                    for a in groups
                    if a[0] >> l & 1
                )
                for l in range(4)
                if not mask >> l & 1
            )
            bounds.append(lower)
        proofs.append(dict(profiles=sorted(groups.items()), bounds=bounds + [1]))
    witnesses = [common, singleload, *ws.values()]
    checked = set()
    for w in witnesses:
        for i, s in enumerate(w):
            assert k <= len(s) <= k + 1
            if (i, str(s)) not in checked:
                _, _, values = compile_path(f["graphs"][i], s)
                assert {f["p"], f["q"], f["z"]} <= values.keys()
                checked.add((i, str(s)))
    costs = {}
    masks = {m for m, v in bases}
    change = any(
        any(m & x == x for m in masks) and any(m & (15 ^ x) == 15 ^ x for m in masks)
        for x in [1, 3, 7]
    )
    for mode, cycle, cap, fee in product(range(2), range(2), range(3), (1, 2)):

        def bound(mask):
            a = mask.bit_count()
            r = proofs[mode]["bounds"][mask]
            if not cycle:
                bill = k + r
                if cap == 0:
                    if not a and not change:
                        bill = max(bill, k + 2)
                    if (
                        a == 1
                        and (1, 1, 2) not in stats
                        and not any(x == 1 and y == 1 for x, y, z in stats)
                    ):
                        bill = max(bill, k + 2)
            else:
                bill = (
                    2 * max(0, r - cap)
                    if cap
                    else max(0, 2 * r - int(a > 0))
                    if a < 4
                    else 0
                )
                if cap == 0 and a <= 1:
                    bill = max(bill, 2)
            return bill * fee + a

        def actual(w):
            d = [keys(path)[mode] for path in w]
            u, v = loads(d, k + (cap or 1), cycle)
            return fee * (u if cap else v) + sum(len(s) - k for s in w)

        lower = [bound(mask) for mask in range(16)]
        choices = list(map(actual, witnesses))
        assert min(lower) == min(choices), (
            f["z"],
            mode,
            cycle,
            cap,
            fee,
            lower,
            choices,
        )
        key = f"{('values', 'wire')[mode]}/{cycle}/{cap}/{fee}"
        costs[key] = [
            min(lower),
            choices.index(min(choices)),
            old["costs"][key][0],
            [m for m, s in enumerate(lower) if s == min(lower)],
        ]
    return dict(
        z=f["z"],
        k=k,
        minimum=len(bases),
        extra=count,
        profiles=proofs,
        tight=sorted(stats.items()),
        witnesses=witnesses,
        costs=costs,
    )


def assemble(mintext, lines):
    faces = get("rotations", XXIII)
    controls = get("rotations", XXIV)
    allsets = [[] for _ in faces]
    for line in mintext.splitlines():
        j, m, *v = map(int, line.split())
        allsets[j].append((m, frozenset(v)))
    out = []
    for j, (f, bases, old) in enumerate(
        zip(faces, allsets, get("rotations"), strict=True)
    ):
        idx, n, *counts = map(int, next(lines).split())
        assert idx == j and n == len(bases)
        assert [sum(m >> i & 1 for m, v in bases) for i in range(4)] == controls[j][
            "values"
        ]["counts"]
        rows = [list(map(int, next(lines).split())) for _ in range(n)]
        assert all(m == r[0] for (m, v), r in zip(bases, rows))
        out.append(price(f, bases, rows, counts, old))
    return out


def run(times, inputs):
    panel = get("rotations", XXIII)
    p, q, g = [panel[0][k] for k in ("p", "q", "graphs")]
    data = [p, q, *(r["z"] for r in panel)]
    for h in g:
        data.extend([len(h), *h])
    text = " ".join(map(str, data)) + "\n"
    with TemporaryDirectory() as d:
        exe = build(d, "rotations", HERE.parent / "twentyfour")
        mintext = check_output([exe], input=text, text=True)
        sections = [[] for _ in panel]
        for line in mintext.splitlines(True):
            i, entry = line.split(" ", 1)
            sections[int(i)].append(entry)
        query = text + "".join(str(len(v)) + "\n" + "".join(v) for v in sections)
        exe = build(d, "rotations", HERE)
        split = build(d, "split", HERE)
        near = build(d, "near", HERE)
        path = d + "/data"
        t = perf_counter()
        with Popen([exe], stdin=-1, stdout=-1) as gen:
            gen.stdin.write(text.encode())
            gen.stdin.close()
            command([split, path], stdin=gen.stdout, check=True)
            assert gen.wait() == 0
        times["sets"] = perf_counter() - t
        t = perf_counter()
        rows = check_output([near, path], input=query, text=True)
        times["overlap"] = perf_counter() - t
        return assemble(mintext, iter(rows.splitlines()))
