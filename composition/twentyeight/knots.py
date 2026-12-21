"""Sharp total and maximum together. Enumerate sufficient triples by exact minors."""

from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twentysix.knots import decode, histories, observe, probes, proof, suff
from .common import HERE, get


def correct(readings, actions):
    out = set()
    for ids in combinations(range(7), 3):
        data = tuple(readings[i] for i in ids)
        if not all(x > 0 and x % 2 for x in data):
            continue
        x = decode(data, tuple(actions[i] for i in ids), allow_invalid=True)
        if x and sum(a != b for a, b in zip(readings, observe(x, actions))) <= 2:
            out.add(x)
    if len(out) != 1:
        raise ValueError("outside decoding radius")
    return out.pop()


def run(times, inputs):
    w, ks = zip(*suff(6))
    assert list(w) == get("knots")["actions"][:248]
    assert not get("reliable")["remaining"]
    with TemporaryDirectory() as d:
        data = "\n".join(
            " ".join(map(str, [len(t), *v])) for t, v in zip(w, probes(ks))
        )
        raw = check_output([build(d, "panel", HERE)], input=data, text=True)
    by = {t[0]: list(map(int, t.split()[1:])) for t in raw.splitlines()}
    pick = by["b"]
    words = [w[i] for i in pick]
    actions = [ks[i] for i in pick]
    assert sum(map(len, words)) == 36
    proofs = [[g, proof([actions[j] for j in g])] for g in combinations(range(7), 3)]
    assert all(v for g, v in proofs)
    count = 0
    for _, x in histories(4):
        for i, j in combinations(range(7), 2):
            r = list(observe(x, actions))
            r[i] += 2
            r[j] += 4
            assert correct(r, actions) == x
            count += 1
    return dict(
        words=words,
        proofs=proofs,
        nodes=by["c"],
        certified={i: k for i, k in enumerate(by["t"]) if k},
        checks=count,
    )
