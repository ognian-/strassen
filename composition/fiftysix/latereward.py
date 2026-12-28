"""Price a second physical destination question using the first bit and reward only."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftyfive.savedbit import ALL, REWARDS, R, archive, past, policy, read, unroll


def native():
    root = "larch3-A18-B18.gDtsiCTc/founder/dictionary.tsv"
    assert (
        sha256((R / root).read_bytes()).hexdigest()
        == past(47, "founders")["pins"][root.removesuffix(".tsv")]
    )
    addr = next(x for x in read(R / root) if x["id"] == "41")
    m, d = [int(addr[k], 16) for k in ("m", "d")]
    absent = [
        f.name
        for f in R.glob("larch3-A32-B32.*")
        if not list(f.glob("**/prefix-*/native.tsv"))
    ]
    hist, pins = archive()
    rows = []
    seen = set()
    for j, (key, registered) in enumerate(zip(ALL, hist, strict=True)):
        with TemporaryDirectory() as tmp:
            base = R / key
            if j >= 8:
                unroll(key, tmp)
                base = Path(tmp)
            folder = base / ("temporal/founders/temporal" if j >= 5 else "temporal")
            tables = {}
            for f in sorted(folder.glob("prefix-*/native.tsv")):
                assert (
                    sha256(f.read_bytes()).hexdigest()
                    == pins[key + "/" + str(f.relative_to(base))]
                )
                for z in read(f):
                    if int(z["step"]) == 0:
                        tables[z["seed"]] = z
                        assert z["key"] not in seen
                        seen.add(z["key"])
            assert len(tables) == 40
            data = []
            for name, *_, saved in registered:
                seed = name.removesuffix("-de-novo")
                clades = {int(v, 16) for v in tables[seed]["clades"].split(",")}
                assert m in clades and not m & d and m | d not in clades
                up = {u for u in clades if u != m and u & m == m}
                down = {u for u in clades if u != d and u & d == d}
                c = 2 + len(up | down)
                a = saved[0]
                assert len(up) == 1 and not up & down
                assert (
                    a[4] == [41]
                    and a[1] == 2
                    and a[3] + a[5] == c
                    and a[-1] == [1, len(down)]
                )
                data.append([seed, len(down), c])
            rows.append([key, data])
    return rows, sorted(absent)


def gross(data, r, h):
    return sum(2 * r - c for seed, q, c in data if q <= h)


def group(data):
    costs = [c for seed, q, c in data]
    proper = [row for row in data if row[1] > 15]
    trials = []
    for j, r in enumerate(REWARDS):
        best = sum(max(0, 2 * r - c) for c in costs)
        blind = max(0, sum(2 * r - c for c in costs))
        low, high = ([row for row in data if int(row[1] > 15) == k] for k in (0, 1))
        attempts = []
        for k, sub in enumerate((low, high)):
            fixed = sum((2 * r - c) * policy(q)[j] for seed, q, c in sub)
            known = max(0, sum(2 * r - c for seed, q, c in sub))
            available = [gross(sub, r, h) for h in range(25)]
            peak = max(available)
            assert peak == sum(max(0, 2 * r - c) for seed, q, c in sub)
            attempts.append(
                [
                    len(sub),
                    fixed,
                    known,
                    peak,
                    available.index(peak),
                    peak - known - len(sub),
                ]
            )
        frozen = sum(y[1] for y in attempts)
        gross2 = sum(
            2 * r - c for seed, q, c in data if policy(q)[j] or (r == 10 and q == 16)
        )
        assert gross2 == best
        trials.append(
            [r, blind, frozen, best, best - int(r == 10) * len(proper), attempts]
        )
    delta = sum(r[3] - r[2] for r in trials)
    assert delta == costs.count(19)
    mix = sum(r[2] - r[1] for r in trials)
    # Worst costs under individual reward choices. The first stored bit
    # remains sunk. Either decline, accept, or read every high-ten request.
    n = len(proper)
    sweeps = []
    for uses in (1, 2, 3, 16, 32, 33, 64, 128):
        no = uses * delta
        read = n * uses
        keep = 2 * n
        common = min(no, read, keep)
        sweeps.append(
            [
                uses,
                no,
                read,
                keep,
                common,
                uses * mix - 2 * len(costs),
                uses * (mix + delta) - 2 * len(costs) - keep,
            ]
        )
    return {
        "r": trials,
        "H": n,
        "gap": delta,
        "cross": 2 * n // delta + 1 if delta else None,
        "use": sweeps,
    }


def run(times, inputs):
    rows, absent = native()
    flat = [z for _, data in rows for z in data]
    freq = Counter(z[2] for z in flat)
    triples = [
        list(a)
        for a in zip(
            *[[v[0] for v in flat if v[-1] == c] for c in (17, 19, 21)], strict=False
        )
    ]
    assert len(triples) == 6 and len({v for q in triples for v in q}) == 18
    cohorts = [
        [key, *[group(g) for g in (data, data[:32], data[32:])]] for key, data in rows
    ]
    mixed = [
        group([v for _, data in rows for v in data[k:t]])
        for k, t in ((0, 40), (0, 32), (32, 40))
    ]
    return {
        "population": sorted(freq.items()),
        "absent": absent,
        "triples": triples,
        "cohorts": cohorts,
        "pooled": mixed,
    }
