"""Fresh matched-order population fixed by observer_contract.md."""

from random import Random
from unittest.mock import patch

from ..fiftyfive import sectorside as lv


def cohort():
    known = lv.cohort()
    used = {tuple(w) for _, w in known}
    nonce = Random(56201)
    found = []
    i = 0
    while len(found) < 32:
        z = list(range(16))
        nonce.shuffle(z)
        if tuple(z) not in used and lv._angles.eligible(z):
            found.append((i, z))
            used.add(tuple(z))
        i += 1
    return known + found


def live():
    old = dict(dict(lv.past(54, "sectors"))["ordered"])
    which = [276, 277, *range(354, 418)]
    banks = {j: list(lv.sectors.read(j)) for j in which}
    raw = "".join(" ".join(map(str, z)) + "\n" for zs in banks.values() for z, _ in zs)
    out = iter(lv.native("sectors", [], raw))
    fresh = []
    for j in which:
        tape = []
        for _, slots in banks[j]:
            a, b, *values = map(int, next(out).split())
            assert 0 <= b <= a <= 2450 and a and len(values) == len(slots)
            tape.append([a, b, values])
        if j in old:
            assert old[j] == tape
        else:
            fresh.append([j, tape])
    assert next(out, None) is None
    return fresh


def run(times, inputs):
    choices = cohort()
    with patch.object(lv._angles, "choices", return_value=choices):
        train = lv.grouped(dict(lv.past(54, "sectors"))["ordered"])
        old = lv.past(55, "sectorside")
        test = lv.grouped(old["scores"])
        controls = [
            [lv.fitted(train, test, q, s) for q in range(5)] for s in (False, True)
        ]
        assert controls == old["fees"]
        scores = live()
        fresh = lv.grouped(scores)
    assert all(
        sum(map(len, z.values())) == 14 and set(z) <= set(range(5)) for _, z in fresh
    )
    return {
        "draws": choices[56:],
        "scores": scores,
        "ordered": [[j, [z.get(q, []) for q in range(5)]] for j, z in train + fresh],
        "controls": controls,
    }
