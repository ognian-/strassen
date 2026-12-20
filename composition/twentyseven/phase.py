"""One paid observation before intervention ordering and an extended signed bank."""

from itertools import permutations
from time import perf_counter
import json

from .common import get, XXV, XXIV
from . import walsh
from ..twentysix import phase as p, chiral

D = chiral.old.D
old = p.old


def reading(mask, positions, labels, current=D, at=0):
    return chiral.row(current, [labels[mask >> i & 1] for i in positions], at)[2]


def records(windows):
    return [
        [q & 255 for q in old.c.j.failures(flags, 48)] for flags, work, z in windows
    ]


def probe(windows):
    tables = records(windows)
    archive = get("chiral")["orders"]
    full = []
    for i, (tag, a, b, pos, f, u, v) in enumerate(chiral.parity_probes()):
        readings = [sum(f[j] for j in t) for t in tables]
        limiting = [sum(f[j] for j in t[::16]) for t in tables]
        exact = True
        for r in archive:
            saved = r["tests"][i]
            assert saved[:4] == [tag, a, b, pos]
            offset = sum(
                n * f[j & 255] for n, j in zip(r["weights"], chiral.jones.LETTERS)
            )
            values = [offset + x + e * f[32] for e in [0, 1] for x in [u, v]]
            assert values == saved[4]
            exact &= len(set(values)) == 4
        full.append([tag, a, b, pos, readings, limiting, exact])
    chosen = next(r for r in full if r[:4] == [D[0], 2, 3, 0])
    assert chosen[4] == [39, 42] and chosen[-1]
    measured = [sum(reading(j, range(8), (2, 3)) for j in t) for t in tables]
    assert measured == chosen[4]
    # Check every full-word current, and all choices through the first
    # cheapest partial ordered observation on this same pair of windows.
    short = []
    import itertools

    for cost in range(1, 10):
        for size in (cost, cost - 1):
            if not 1 <= size <= 8:
                continue
            for ids in itertools.combinations(range(8), size):
                for pair in permutations(range(4), 2):
                    for tag in [D, chiral.old.SIGNED]:
                        for at in [-1] if size == cost else range(size + 1):
                            q = [
                                sum(reading(m, ids, pair, tag, at) for m in t)
                                for t in tables
                            ]
                            if q[0] != q[1]:
                                short.append([ids, pair, tag[0], at, q])
        if short:
            break
    assert short
    rotated = [
        sum(
            reading(m, [(i + j) % 8 for i in range(8)], (2, 3))
            for j in range(8)
            for m in t
        )
        for t in tables
    ]
    return dict(
        records=tables,
        full=full,
        chosen=chosen,
        attachments=9,
        short=short,
        least=cost,
        cyclic=[72, rotated],
        exact=[r["best"] for r in archive],
        stage=sum(r[4][0] != r[4][1] for r in full),
        joint=sum(r[-1] and r[4][0] != r[4][1] for r in full),
    )


def cutoff(original, windows):
    record = original["jones"]["families"][10]
    assert record["pairs"] == [3, 4] and record["segment"] == [0, 7]
    delta = []
    paths = [s["prefix"] for s in record["programs"]]

    def counts(path):
        complete = path + sorted(set(range(14)) - set(path))
        return old.direct(windows[0], complete)

    base = counts(paths[1])
    for i in [0, 2]:
        changes = [v - u for u, v in zip(base, counts(paths[i]))]
        assert min(changes) >= 0 and changes[0] == 0 and sum(changes) > 0
        forms = [old.old.plane(old.prev.weight(2, 2, *s), changes) for s in old.SIGNS]
        assert all(m == 0 and a > 0 and b > 0 for m, a, b in forms)
        delta.append(dict(path=paths[i], changes=changes, forms=forms))
    return dict(first="infinity", base=paths[1], delta=delta, count=record["count"])


def conditional(saved, clocks):
    groups = saved["jones"]["families"]
    results = []
    for lo, hi in p.SEGMENTS:

        def entry(m):
            r = next(t for t in groups if t["segment"] == [lo, hi] and t["pairs"] == m)
            assert len(r["programs"]) == 1
            q = r["programs"][0]
            return dict(prefix=q["prefix"], peak=q["peak"], count=q["count"])

        head = entry([0, 4])
        shifted = entry([4, 5])
        upper = old.maximum([tuple(s["peak"]) for s in (head, shifted)], clocks)
        before = (
            [0, saved["tail"]["optimum"], 0, 0] if lo == 6 else entry([0, 5])["peak"]
        )
        assert upper["ties"] == [0]
        paid = list(upper["polynomial"])
        paid[1] += 9
        fee = old.bounds(tuple(paid), clocks)
        prior = old.bounds(tuple(before), clocks)
        assert fee[1] < prior[0] if lo == 6 else fee[0] > prior[1]
        results.append(
            dict(
                segment=[lo, hi],
                before=before,
                branches=[head, shifted],
                conditioned=upper["polynomial"],
                paid=paid,
                saving=[prior[0] - fee[1], prior[1] - fee[0]],
                independent=head["count"] * shifted["count"],
            )
        )
    return results


def augmented():
    oldbank = get("phase", XXV)["walsh"]
    rows = list(oldbank["bank"])
    programs = list(walsh.prior.fresh())
    programs.extend(
        zip(["opposite_chain", "opposite_fork", "isolated"], walsh.last.examples())
    )
    programs.extend(zip(["same_chain", "same_fork"], list(walsh.examples())[:2]))
    seen = set()
    for name, q in programs:
        code = walsh.prior.literal(q)
        assert code not in seen
        seen.add(code)
        rows.extend([name, k, old.prev.program(q, k, False)] for k in (0, 8))
    assert len(rows) == 30
    return dict(pairs=oldbank["pairs"], bank=rows)


def run(times, inputs):
    started = perf_counter()
    saved = get("phase")
    clocks = p.extend(get("clocks", XXV))
    replay = p.run({}, inputs)
    assert json.loads(json.dumps(replay)) == saved
    assert saved["tail"]["optimum"] == 22356 and saved["tail"]["orders"] == 7247894
    times["legacy"] = perf_counter() - started
    started = perf_counter()
    cases, windows = p.scenarios(
        get("phase", XXIV)["jones"], get("phase", XXV)["jones"], clocks
    )
    signal = probe(windows)
    prices = conditional(saved, clocks)
    end = cutoff(saved, windows)
    times["ordered"] = perf_counter() - started
    started = perf_counter()
    bank = augmented()
    out = p.solve_walsh(bank, clocks, len(bank["bank"]))
    times["signed"] = perf_counter() - started
    started = perf_counter()
    extra = submenus(bank, clocks)
    times["submenus"] = perf_counter() - started
    started = perf_counter()
    peaks = schedules(bank)
    times["storage"] = perf_counter() - started
    return dict(
        probe=signal,
        prices=prices,
        cutoff=end,
        bank=bank["bank"],
        phase=out,
        submenus=extra,
        schedules=peaks,
        prior=[saved["tail"]["optimum"], saved["tail"]["orders"]],
    )


def submenus(bank, clocks):
    # Post hoc interaction test. Each of the nine additions is an
    # independently selectable pair of physical orientations.
    forms = p.program_forms(bank["pairs"], bank["bank"])
    losses = [
        [sorted({old.old.sub(r[i], r[j]) for r in forms}) for j in range(30)]
        for i in range(30)
    ]
    out = []
    for lo, hi in p.SEGMENTS:
        matrix = [
            [
                old.maximum([p.reduce(v, t) for v in rows for t in (lo, hi)], clocks)[
                    "polynomial"
                ]
                for rows in row
            ]
            for row in losses
        ]
        groups = {}
        menus = []
        for mask in range(512):
            ids = [j for j in range(30) if j < 12 or mask >> (j // 2 - 6) & 1]
            lower = [
                old.maximum([matrix[i][j] for j in ids], clocks)["polynomial"]
                for i in ids
            ]
            opt = old.maximum(lower, clocks, -1)
            win = [ids[i] for i in opt["ties"]]
            for i in win:
                groups.setdefault((i, opt["polynomial"]), set()).update(ids)
            menus.append([mask, opt["polynomial"], win])
        proofs = []
        for (i, key), ids in groups.items():
            proof = p.certify([v for j in ids for v in losses[i][j]], clocks, lo, hi)
            assert proof["peak"] == key
            proofs.append([i, sorted(ids), proof])
        out.append(dict(segment=[lo, hi], menus=menus, certificates=proofs))
    return out


def schedules(bank):
    # All sixteen inputs available and charged at the start. No
    # recomputation and all outputs retained. Arithmetic dependencies
    # are independent of signs, scales and input orientation.
    from ..twentythree.walsh import circuits

    programs = circuits()
    programs.update(walsh.prior.circuits())
    programs.update(
        zip(["opposite_chain", "opposite_fork", "isolated"], walsh.last.examples())
    )
    programs.update(zip(["same_chain", "same_fork"], list(walsh.examples())[:2]))
    assert len(programs) == 15
    output = []
    for label, q in programs.items():
        walsh.prior.literal(q)
        for k in (0, 8):
            assert [label, k, old.prev.program(q, k, False)] in bank["bank"]
        output.append(schedule(label, q, False))
        if label.startswith("same"):
            output.append(schedule(label, q, True))
    return output


def schedule(label, q, barrier):
    ops = q["ops"]
    end = len(ops) + 16
    used = [0] * (end + 1)
    parents = [0] * (end + 1)
    prior = [0] * (end + 1)
    keep = {abs(j) for j in q["outputs"]}
    for i, (a, b, _) in enumerate(ops, 17):
        for j in (abs(a), abs(b)):
            if j:
                used[j] |= 1 << i
                parents[i] |= 1 << j
    if barrier:
        h = q["mixed"][-1]
        for j in range(h + 1, end + 1):
            prior[j] = (1 << (h + 1)) - 1

    def slots(q):
        while q:
            i = (q & -q).bit_length() - 1
            q -= 1 << i
            yield i

    seen = set()

    def descend(left, space):
        if not left:
            return []
        if left in seen:
            return
        seen.add(left)
        options = []
        for i in slots(left):
            if (prior[i] | parents[i]) & left:
                continue
            fresh = left ^ (1 << i)
            n = sum(j not in keep and not (used[j] & fresh) for j in slots(parents[i]))
            if n:
                # A ready consumer that retires any operand can move
                # first without increasing the peak of any completion.
                order = descend(fresh, space + n - 1)
                return None if order is None else [i] + order
            options.append(i)
        if space > 0:
            for i in options:
                order = descend(left ^ (1 << i), space - 1)
                if order is not None:
                    return [i] + order

    full = (1 << (end + 1)) - (1 << 17)
    price = 20
    counts = {}

    def test(capacity):
        seen.clear()
        path = descend(full, capacity - 16)
        counts[capacity] = len(seen)
        return path

    order = test(price)
    while order is None:
        price += 1
        order = test(price)
    while price > 16 and price - 1 not in counts:
        cheaper = test(price - 1)
        if cheaper is None:
            break
        order = cheaper
        price -= 1
    live = set(range(1, 17))
    widths = []
    retired = []
    left = full
    for i in order:
        assert left >> i & 1 and not (prior[i] & left)
        assert set(slots(parents[i])) <= live
        left ^= 1 << i
        dead = [j for j in sorted(live) if j not in keep and not (used[j] & left)]
        live.difference_update(dead)
        live.add(i)
        retired.append(dead)
        widths.append(len(live))
    assert not left and live == keep and max(widths) == price
    if barrier:
        assert set(order[: h - 16]) == set(range(17, h + 1))
        assert any(q["mixed"][2] in dead for dead in retired[: h - 16])
    return dict(
        name=label,
        barrier=barrier,
        price=price,
        visits=sorted(counts.items()),
        order=order,
        widths=widths,
        retired=retired,
    )
