"""Training-only evaluation using a preview retained for the fitted instrument."""

from functools import cache
from itertools import chain
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.choicespilots import SEQUENCE, bill, collisions, pilot
from ..fiftysix.anglepick import compare, expose, fit
from ..fiftysix.angleseries import cohort, lv


def cohort58():
    choices = cohort()
    seen = {tuple(z) for i, z in choices}
    gen = Random(582021)
    i = 0
    while len(choices) < 104:
        z = list(range(16))
        gen.shuffle(z)
        if tuple(z) not in seen and lv._angles.eligible(z):
            choices.append((i, z))
            seen.add(tuple(z))
        i += 1
    return choices


def population():
    choices = cohort58()
    with patch.object(lv._angles, "choices", return_value=choices):
        banks = {j: list(lv.sectors.read(j)) for j in (276, 277, *range(418, 450))}
        layouts = []
        plan = []
        for j, chart in banks.items():
            for i, (z, items) in enumerate(chart):
                ((k, (_, (_, b))),) = [
                    (k, v) for k, v in enumerate(items) if v[1][0] == lv._angles.KEY
                ]
                assert z[5 + k] == items[k][0][3][-1] == z[35 + k]
                layouts.append([*z[:2], 3 + k, *z[2:]])
                plan.append([j, i, k, b])
        with TemporaryDirectory() as d:
            src = Path(__file__).with_name("_choicessector.cpp")
            exe = Path(d) / "contrast"
            check_output(
                ["g++", "-std=c++20", "-O3", "-march=native", str(src), "-o", str(exe)]
            )
            data = "".join(" ".join(map(str, z)) + "\n" for z in layouts)
            output = check_output([str(exe)], input=data, text=True).splitlines()
        old = dict(dict(lv.past(54, "sectors"))["ordered"])
        arr = {j: [[] for i in range(5)] for j in banks}
        audit = []
        for (j, i, k, b), line in zip(plan, output, strict=True):
            a, c, v = map(int, line.split())
            assert 0 <= c <= a <= 2450 and a > 0
            if j < 400:
                oa, oc, ov = old[j][i]
                assert [a, c, v] == [oa, oc, ov[k]]
            arr[j][b].append((v > 0) - (v < 0))
            audit.append([j, i, k, b, a, c, v])
        charts = list(map(list, arr.items()))
    assert charts[:2] == past(56, "angleseries")["ordered"][34:36]
    assert all(sum(map(len, g)) == 14 for i, g in charts)
    return choices[88:], charts[2:], audit


def menu(training):
    fits = []
    for group in (training[0] + training[1], *training):
        fits.append([fit([x[q] for x in group], 7, 1) for q in range(5)])

    @cache
    def read(tags, i):
        m, j = divmod(i, 4)
        return tuple(fits[m][b](x, j) for b, x in enumerate(tags))

    def decide(chart, i, probe=None, reuse=False):
        j = i % 4
        readings = read(tuple(x for x, _ in chart), i)
        refunded = 0
        if reuse and probe is not None:
            b, k = SEQUENCE[probe]
            refunded = k * readings[b][1]
        return (
            int(j >= 2)
            + sum(a[1] for a in readings)
            + int(probe is not None)
            - refunded,
            [a for a, _ in readings],
        ), refunded

    return decide


def session(ordered, even):
    if even:
        ordered = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in ordered]
    train = [expose(ordered[:64], r) for r in range(2)]
    held = [expose(ordered[64:], r) for r in range(2)]
    samples = list(chain(*train))
    decide = menu(train)

    def score(pop, i, j, reuse):
        return sum(bill(decide(c, i, j, reuse)[0], c, 7) for c in pop)

    baseline = min((score(samples, i, None, False), i) for i in range(12))
    policies = []
    for reuse in (False, True):
        for j in (None, *range(10)):
            groups = {}
            for c in samples:
                groups.setdefault("all" if j is None else pilot(c)[j], []).append(c)
            best = {
                a: min((score(g, i, j, reuse), i) for i in range(12))
                for a, g in groups.items()
            }
            risks = []
            for c in chain(*held):
                x = "all" if j is None else pilot(c)[j]
                i = best.get(x, baseline)[1]
                A, k = decide(c, i, j, reuse)
                risks.append(
                    [
                        i,
                        k,
                        int(x == "."),
                        bill(A, c, 7),
                        *compare(A, decide(c, baseline[1])[0], c, 7),
                    ]
                )
            n = len(held[0])
            policies.append(
                {
                    "probe": j,
                    "reuse": reuse,
                    "fit": best,
                    "cost": sum(a for a, i in best.values()),
                    "checks": risks,
                    "sums": [
                        list(map(sum, zip(*q, strict=True)))
                        for q in (risks[:n], risks[n:])
                    ],
                }
            )

    def winner(j):
        return min(range(j, j + 11), key=lambda q: policies[q]["cost"])

    return {
        "old": baseline,
        "winners": [winner(0), winner(11)],
        "offers": policies,
        "overlaps": collisions(held),
    }


def run(times=None, inputs=None):
    draws, new, records = population()
    old = past(56, "angleseries")["ordered"]

    def overlaps(even):
        records = old[64:]
        if even:
            records = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in records]
        return collisions([expose(records, r) for r in range(2)])

    return normalized(
        {
            "draws": draws,
            "scores": records,
            "extra": new,
            "tests": [session(old[:64] + new, r) for r in (False, True)],
            "old": [overlaps(r) for r in (False, True)],
        }
    )
