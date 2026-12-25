"""Price whole blind attempts with and without a priority projection."""

from collections import Counter
from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fortyseven.common import get
from . import _larch as u
from . import _trees as tr


def agenda(t):
    from u31_spr import regrafts

    head = sorted(regrafts(t))
    yield from head
    seen = {t, *head}
    for v in head:
        for x in sorted(regrafts(v)):
            if x not in seen:
                seen.add(x)
                yield x


def offers(row, binary, times):
    from u31_spr import regrafts

    begin = perf_counter()
    r = u.local(row)
    start = tr.rank(r.start)
    n = r.size
    first = len(regrafts(r.start))
    fee = r.width + (n - 2) * first
    limits = [8, 24, 64]
    a = min(limits[-1], first)
    prices = row["fees"]
    saved = max(0, prices["largest"] - prices["projected_writes"])
    small = a + fee // n
    large = a + saved // n
    ids = []
    trees = {}
    need = max(small, large, first)
    for t in agenda(r.start):
        i = tr.rank(t)
        if len(ids) < max(first, small):
            trees[i] = t
        ids.append(i)
        if len(ids) == need:
            break
    assert start not in ids and len(ids) == len(set(ids))
    assert len(trees) == max(first, small)
    price = {i: r.price(t) for i, t in trees.items()}
    split = Counter()
    for col in zip(*row["words"], strict=True):
        split[sum(1 << j for j, s in enumerate(col[:-1]) if s != col[-1])] += 1

    def displayed(i):
        return sum(
            split[u[0]] for u in tr.nodes(trees[i]) if len(u) > 1 and u[0] != r.all
        )

    head = ids[:first]
    best = sorted(head, key=lambda i: -displayed(i))
    assert all(tr.unrank(n, i) == trees[i] for i in trees)
    trials = []
    opt = set(row["support"]["ranks"])

    def read(order, limit):
        crew = order[:limit]
        billed = [(r.score, start), *((price[i], i) for i in crew)]
        score, champion = min(billed)
        assert score >= row["stats"]["price"]
        return [len(crew), score, champion, sum(i in opt for _, i in billed)]

    for k in limits:
        lim = min(first, k)
        trials.append(
            [lim, read(best, lim), read(head, lim), read(ids, lim + fee // n)]
        )

    data = [n, r.width, start, len(trees), large, len(ids), *row["words"], *ids]
    start_cpu = perf_counter()
    text = invoke(
        [binary],
        input=" ".join(map(str, data)),
        text=True,
        check=True,
        capture_output=True,
    ).stdout
    times[row["key"]] = [start_cpu - begin, perf_counter() - start_cpu]
    changed = []
    seen = 0
    for line in text.splitlines():
        field, *fields = line.split()
        z = list(map(int, fields))
        if field == "initial":
            assert z == [r.score]
        elif field == "price":
            assert ids[seen] == z[0] and price[z[0]] == z[1]
            seen += 1
        elif field == "changed":
            changed.append(z)
            assert sum(tr.score(tr.unrank(n, z[2]), row["words"])) == z[1]
        else:
            assert field == "answer"
            paid, _, score, *champions = z
    assert seen == min(large, len(trees))
    assert paid == min(tr.volume(n) - 1, large)
    assert len(champions) == len(set(champions))
    if score == row["stats"]["price"]:
        assert set(champions) <= opt
    else:
        assert score > row["stats"]["price"]
        assert all(r.price(tr.unrank(n, i)) == score for i in champions)
    return {
        "key": r.name,
        "first": first,
        "initial": r.score,
        "fee": fee,
        "trials": trials,
        "distinct_attempts": len(ids),
        "blind_refund": {
            "saved": saved,
            "spent": (paid - a) * n,
            "paid": paid,
            "score": score,
            "winners": len(champions),
            "changes": changed,
        },
    }


def run(times, inputs):
    data = get("centroid", inputs)
    with u.imports(), TemporaryDirectory() as tmp:
        exe = Path(tmp) / "blind"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                "-Werror",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        return [offers(row, exe, times) for row in data]
