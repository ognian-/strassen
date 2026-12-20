"""Quartic spectra on real source losses and an editable observation alias."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from ..ten import digits as pre
from ..twelve import digits as route
from ..twelve import union as u
from ..twentythree.union import projection

N = 1282529
START = (0x1EEE, 0x2EEE)
TAIL = (4369, 8465)


def menus():
    for tail in range(4):
        head = [i for i in range(16) if i // 4 != tail]
        for pair in combinations(range(4 * tail, 4 * tail + 4), 2):
            yield head + list(pair)


def acquire():
    source = json.loads((ARCHIVE / "faces.json").read_text())["harmonic"]
    bases = source["bases"]
    graph = pre.extract(json.loads((pre.NINE / "geometry.json").read_text())["full"])[N]
    names = route.routes(N, graph)
    before = route.rebase(N, names, [])
    assert len(names) == 71 and len(before) == 37
    raw = [u.observe(before, b) for b in bases]
    if any(len(r) != 1 for r in raw):
        raise ArithmeticError("singletons")
    args = [str(len(names) + 1)]
    for k in range(-1, len(names)):
        loops = route.rebase(N, names, [k])
        if k >= 0:
            q, carry = projection(before, loops)
        for b, (r,) in zip(bases, raw, strict=True):
            x = carry(r) if k >= 0 else r
            if u.observe(loops, b) != ([x] if any(x) else []):
                raise ArithmeticError("columns")
            args.append(" ".join(str(u.parity([t >> j for t in x])) for j in range(3)))
    with TemporaryDirectory(prefix="xxiv-digits-") as tmp:
        result = check_output(
            [build(tmp, "harmonics", Path(__file__).parent)], input="\n".join(args).encode()
        )
    stride = 4 << 16
    if len(result) != (len(names) + 1) * stride:
        raise ArithmeticError("bytes")
    tables = {}
    ids = []
    for i in range(len(names) + 1):
        block = result[i * stride : (i + 1) * stride]
        key = (37 if not i else 36, block)
        ids.append(tables.setdefault(key, len(tables)))
    return bases, names, ids, list(tables)


def tables(width, block, d):
    # The first two bytes per mask refer to independent singleton flags.
    # Joint flags follow in the same depth order.
    left = block[d - 2 :: 4]
    right = block[d::4]
    a = [1 << (width - r) for r in left]
    gaps = [x - (1 << (width - r)) for x, r in zip(a, right)]
    error = u.zeta(u.coefficients(gaps))
    actual = [(1 << width) - x for x in u.zeta(u.coefficients(a))]
    return error, actual, u.coefficients(gaps)


def slots(menu, alias):
    a = menu[:-1] + [menu[-2]] if alias else menu
    out = [0]
    for i in a:
        out.extend([s | (1 << i) for s in out])
    return out


def spectrum(values, m):
    live = [1 << i for i in range(14) if not m >> i & 1]
    sub = [0]
    for i in live:
        sub.extend([s | i for s in sub])
    # Each live future extends in 2^|m| ways. All other frequencies vanish.
    return {
        t: z
        for t in sub
        if (z := sum((-1) ** ((t & s).bit_count()) * values[m | s] for s in sub) << m.bit_count())
    }


def signed(m):
    return tuple((-1) ** ((m & i).bit_count()) for i in TAIL)


def costs(pairset):
    from itertools import product

    rows = [
        [9 // ((2 + s * x) * (2 + t * y)) for x, y in sorted(pairset)]
        for s, t in product((-1, 1), repeat=2)
    ]
    factors = u.smith(rows)
    if len(factors) != len(pairset):
        raise ArithmeticError("reciprocal")
    return factors


def compare(values):
    left, right = [spectrum(values, m) for m in START]
    difference = sorted(
        [t, left.get(t, 0), right.get(t, 0)]
        for t in left.keys() | right.keys()
        if left.get(t) != right.get(t)
    )
    deg = min((t.bit_count() for t, a, b in difference), default=-1)
    if any(t.bit_count() > 4 for t in left.keys() | right.keys()):
        raise ArithmeticError("high mode")
    # Check every future by reducing to its five possibly active bits.
    addresses = [0]
    for x in (1, 16, 256, 4096, 8192):
        addresses.extend([k | x for k in addresses])
    changed = Counter()
    for s in addresses:
        true = values[s | START[0]] - values[s | START[1]]
        predicted = sum((a - b) * (-1) ** ((s & t).bit_count()) for t, a, b in difference)
        if true << 14 != predicted:
            raise ArithmeticError("inversion")
        changed[true] += 512
    labels = [t for t in TAIL if left.get(t, 0) != right.get(t, 0)]
    pairs = {tuple(x if bit in labels else 1 for bit, x in zip(TAIL, signed(s))) for s in addresses}
    smith = costs(pairs)
    retained = 2 ** len(labels)
    if len(smith) != retained:
        raise ArithmeticError("retained signs")
    return dict(
        smith=smith,
        first=deg,
        initial=[values[m] for m in START],
        spectra=[sorted(left.items()), sorted(right.items())],
        difference=difference,
        counts=sorted(changed.items()),
        retained=retained,
    )


def verify(tables_, loops, bases):
    for (width, block), paths in zip(tables_, loops, strict=True):
        if width != len(paths):
            raise ArithmeticError("width")
        rows = [u.observe(paths, b) for b in bases]
        singles = [u.flags(u.reduce_flags(r)) for r in rows]
        masks = [0, 65535, *[1 << i for i in range(16)]]
        for w in menus():
            axes = slots(w, False)
            masks.extend(axes[m] for m in (*START, START[0] | 8192))
        for m in set(masks):
            chosen = [i for i in range(16) if m >> i & 1]
            joint = u.flags(u.reduce_flags([v for i in chosen for v in rows[i]]))
            separate = [u.basis([v for i in chosen for v in singles[i][d]]) for d in (1, 2)]
            if bytes(map(len, separate + joint[1:])) != block[4 * m : 4 * m + 4]:
                raise ArithmeticError("ranks")


def run(times, inputs):
    started = perf_counter()
    bases, names, ids, pack = acquire()
    loops = [route.rebase(N, names, [ids.index(k) - 1]) for k in range(len(pack))]
    verify(pack, loops, bases)
    times["ranks"] = perf_counter() - started
    started = perf_counter()
    codes = {}
    records = []
    spectra = []
    totals = Counter()
    cases = []
    client = list(menus())
    lookups = [slots(menu, alias) for menu in client for alias in (False, True)]
    for i, (width, block) in enumerate(pack):
        both = [tables(width, block, d)[0] for d in (2, 3)]
        row = []
        for j, index in enumerate(lookups):
            values = []
            for d, table in enumerate(both, 2):
                v = compare([table[k] for k in index])
                code = json.dumps(v, sort_keys=True)
                if code not in codes:
                    codes[code] = len(spectra)
                    spectra.append(v)
                values.append(codes[code])
                totals[(int(i > 0), j % 2, d, v["first"], v["retained"])] += ids.count(i)
            row.append(values)
        cases.append(row)
        records.append([width, compress(block, 9).hex()])
    old = json.loads((ARCHIVE / "faces.json").read_text())["harmonic"]
    if any(spectra[x[0]]["first"] != 4 or spectra[x[1]]["first"] == 4 for x in cases[0][::2]):
        raise ArithmeticError("XXIII")
    if old["tests"][1]["witness"] is not None or old["tests"][1]["cover"][-1][:3] != [16, 1, 0]:
        raise ArithmeticError("original coverage")
    times["signed_modes"] = perf_counter() - started
    signs = []
    for tied in (0, 1):
        for prefix in (0, 4096, 8192, 12288, *START, 0x3EEE):
            counts = Counter(
                signed(s | prefix) for s in range(16384) if not tied or (s >> 12) in (0, 3)
            )
            signs.append([tied, prefix, costs(counts), sorted(counts.items())])
    return dict(
        bases=bases,
        components=names,
        menus=client,
        profile=ids,
        ranks=records,
        readings=cases,
        spectra=spectra,
        totals=[[*k, v] for k, v in sorted(totals.items())],
        reciprocal=signs,
    )
