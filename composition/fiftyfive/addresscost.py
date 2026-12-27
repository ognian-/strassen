"""A union of paths prices a two-node move before any site is scored."""

import os
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .savedbit import ALL, R, archive, past, read, unroll


def depths(clades, m, d):
    assert not m & d

    def above(x):
        return sum(x != v and v & x == x for v in clades)

    return 1 + above(m), 1 + above(d), sum(v & (m | d) == (m | d) for v in clades)


def move(e, t, clades, m, d):
    cut, dest, lca = depths(clades, m, d)
    assert m in clades and not m & d and (m | d) not in clades and d in e.tips
    start = e.work["join"]
    child = e.move(t, (m, d))
    cost = e.work["join"] - start + 1
    assert cost == cut + dest - lca
    return cut, dest, lca, cost, child


def run(times, inputs):
    hist, pins = archive()
    src = past(47, "founders")["pins"]
    path = Path(os.environ["OGI_PHYLO"]) / "tests/topology_family"
    sys.path.insert(0, str(path))
    for k in ("a15_founder", "t18_founder_addresses"):
        assert sha256((path / (k + ".py")).read_bytes()).hexdigest() == src[k]
    from a15_founder import Experiment, parse
    from t18_founder_addresses import Shape

    e = Experiment(R)
    folder = "larch3-A18-B18.gDtsiCTc/founder/dictionary"
    book = R / (folder + ".tsv")
    assert sha256(book.read_bytes()).hexdigest() == src[folder]
    addr = next(x for x in read(book) if x["id"] == "41")
    m, d, x = [int(addr[k], 16) for k in ("m", "d", "x")]
    assert not x and m.bit_count() == 6 and d.bit_count() == 1
    sheets = [Counter() for _ in range(3)]
    timeline = Counter()
    counter = Counter()
    for j, (key, registered) in enumerate(zip(ALL, hist, strict=True)):
        with TemporaryDirectory() as tmp:
            base = R / key
            if j >= 8:
                unroll(key, tmp)
                base = Path(tmp)
            root = base / ("temporal/founders/temporal" if j >= 5 else "temporal")
            tables = {}
            for f in sorted(root.glob("prefix-*/native.tsv")):
                assert (
                    sha256(f.read_bytes()).hexdigest()
                    == pins[key + "/" + str(f.relative_to(base))]
                )
                for z in read(f):
                    tables[z["seed"], int(z["step"])] = z
            assert len(tables) == 120
            for name, *_, data in registered:
                a = data[0]
                assert a[4] == [41]
                seed = name.removesuffix("-de-novo")
                history = []
                for step in range(3):
                    rec = tables[seed, step]
                    clades = parse(rec["clades"])
                    t = Shape(e, clades).render(e)
                    fee = e.score(t)
                    assert t.key.hex() == rec["key"] and fee == int(rec["score"])
                    if m not in clades or (m | d) in clades:
                        assert step
                        history.append("absent" if m not in clades else "sibling")
                        sheets[step][history[-1], 0, 0, 0, 0, 0, 0] += 1
                        continue
                    u, v, h, c, b = move(e, t, clades, m, d)
                    gain = fee - e.score(b)
                    matches = int(
                        step < 2 and tables[seed, step + 1]["key"] == b.key.hex()
                    )
                    sheets[step]["valid", u, v, h, c, gain, matches] += 1
                    history.append("valid")
                    if not step:
                        assert (
                            a[3] + a[5] == c
                            and gain == a[1]
                            and [u - 1, v - 1] == a[-1]
                        )
                        for y in sorted(e.tips):
                            if y & m or (m | y) in clades:
                                continue
                            p, q, lca, price, b = move(e, t, clades, m, y)
                            if lca:
                                counter[p, lca, price - q] += 1
                                break
                timeline[tuple(history)] += 1
    return {
        "steps": [sorted(z.items()) for z in sheets],
        "timeline": sorted(timeline.items()),
        "other": sorted(counter.items()),
    }
