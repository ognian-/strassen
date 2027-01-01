"""Two freshly measured 16-leaf tapes plus decisions on exceptional ties."""

from collections import Counter
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ..fiftyeight.choicesreuse import cohort58, lv
from ..sixty.choicesangles import blockers, cuts, data, deploy, past
from ..sixty.choicesbase import emit


def draws():
    choices = cohort58()
    used = {tuple(x) for _, x in choices}
    gen = Random(592021)
    i = 0
    while len(choices) < 106:
        z = list(range(16))
        gen.shuffle(z)
        if tuple(z) not in used and lv._angles.eligible(z):
            choices.append((i, z))
            used.add(tuple(z))
        i += 1
    gen = Random(612021)
    i = -1
    seen = 0
    picks = []
    while len(picks) < 10 and seen < 2056:
        i += 1
        z = list(range(16))
        gen.shuffle(z)
        if tuple(z) in used or not lv._angles.eligible(z):
            continue
        seen += 1
        choices.append((i, z))
        used.add(tuple(z))
        k = 242 + 2 * (len(choices) - 1)
        flags = []
        with patch.object(lv._angles, "choices", return_value=choices):
            for j in (k, k + 1):
                for w, p, q, a, b, g, D in lv._angles.groups(j):
                    for d in D:
                        if all(r & t in (0, t) for r in (p, q) for t in [*b, d]):
                            flags.append((j, w, d))
        if seen <= 8 or flags:
            picks.append((k, i, z, flags))
    return choices, seen, picks


def panel():
    choices, n, picks = draws()
    inputs = []
    keys = []
    events = []
    charts = [{}, {}]
    with patch.object(lv._angles, "choices", return_value=choices):
        for k, r, F, flags in picks:
            for j in (k, k + 1):
                a = lv._angles.eligible(F)
                (b,) = set.intersection(*(set(g[-1]) for g in lv._angles.groups(j))) - {
                    a
                }
                assert not a & b
                for d in charts:
                    d[j] = [[] for _ in range(5)]
                for u, (z, items) in enumerate(lv.sectors.read(j)):
                    p, q = z[:2]
                    R = z[32:]
                    D = [t[0][3][-1] for t in items]
                    binid = items[D.index(a)][1][1]
                    for h, T in enumerate((a, b)):
                        t = 3 + D.index(T)
                        assert R[t] == z[t + 2] == T
                        inputs.append([p, q, t, *z[2:]])
                        keys.append((j, u, h, binid, T))
                    if all(r & t in (0, t) for t in R[:2] for r in (p, q)):
                        stable = [t for t in D if all(r & t in (0, t) for r in (p, q))]
                        for d in stable:
                            events.append((j, u, p, q, d, z[2:32], R, D))
    with TemporaryDirectory() as td:
        prog = Path(td) / "price"
        src = Path(__file__).parents[1] / "fiftyeight" / "_choicessector.cpp"
        check_output(
            ["g++", "-std=c++20", "-O3", "-march=native", str(src), "-o", str(prog)]
        )
        raw = check_output(
            [str(prog)],
            input="".join(" ".join(map(str, row)) + "\n" for row in inputs),
            text=True,
        )
    tape = []
    for (j, u, h, g, t), line in zip(keys, raw.splitlines(), strict=True):
        a, b, v = map(int, line.split())
        assert 0 <= b <= a <= 2450 and a
        charts[h][j][g].append((v > 0) - (v < 0))
        tape.append([j, u, h, g, t, a, b, v])
    old, _ = data()
    reports = []
    for lo, hi in ((0, 16), (16, 20)):
        if len(picks) * 2 < hi:
            continue
        boards = [
            A[:64] + list(B.items())[lo:hi] for A, B in zip(old, charts, strict=True)
        ]
        reports.append([deploy(boards, r) for r in (False, True)])
    return {
        "draws": picks,
        "checked": n,
        "events": events,
        "paired": tape,
        "reports": reports,
    }


def exceptions(events):
    jobs = []
    for _, _, p, q, d, L, R, D in events:
        assert d in L and d in R
        assert any(z & t not in (0, t) for t in D for z in [p, q])
        for labels in [L, R]:
            jobs.append([p, q, d, *labels])
    with TemporaryDirectory() as td:
        prog = Path(td) / "test"
        src = Path(__file__).parents[1] / "sixty" / "choicesexception.cpp"
        check_output(["g++", "-std=c++20", "-O2", str(src), "-o", str(prog)])
        raw = check_output(
            [str(prog)],
            input="".join(" ".join(map(str, row)) + "\n" for row in jobs),
            text=True,
        )
    records = raw.split("-\n")
    assert records.pop() == ""
    samples = []
    for k, (j, i, p, q, d, L, R, D) in enumerate(events):
        right = cuts(R, R.index(d))
        for a, b in zip(
            records[2 * k].splitlines(), records[2 * k + 1].splitlines(), strict=True
        ):
            x, u, a0 = map(int, a.split())
            y, v, b0 = map(int, b.split())
            assert x == y
            if u != v or any(x & t not in (0, t) for t in R[:2]):
                continue
            mixed = blockers(b0 & 255, right)[:2]
            free = blockers(b0, right)[:2]
            samples.append([j, i, d, x, u, a0, b0, mixed, free])
    return samples


def prices(fresh):
    import itertools

    old = []
    for j, u, _p, _q, d, _mixed, _L, _R, test, _changes in past(60, "choicesexception")[
        "tests"
    ]:
        for x, c, e, left, right, before, after in test:
            if c == e:
                old.append([j, u, d, x, c, left, right, before, after])
    assert len(old) == 71 and sum(t[-1] != t[-2] for t in old) == 45

    def move(samples, i):
        return [int(a[i] != b[i]) for *_, a, b in samples]

    def paid(n, i):
        choices = []
        for probes in itertools.combinations(range(1, 16), n):

            def key(t, probes=probes):
                return sum(((t[6] >> p) & 1) << k for k, p in enumerate(probes))

            fees = Counter()
            for row, t in zip(old, move(old, i), strict=True):
                fees[key(row)] += 1 if t else -1
            base = int(sum(fees.values()) > 0)
            use = {k: int(v > 0) for k, v in fees.items()}
            rows = []
            for sample in (old, fresh):
                errors = [
                    j
                    for j, (row, t) in enumerate(
                        zip(sample, move(sample, i), strict=True)
                    )
                    if use.get(key(row), base) != t
                ]
                rows.append([n * len(sample) + 10 * len(errors), errors])
            choices.append([rows[0][0], list(probes), rows[1][0], rows, use, base])
        winner = min(choices)
        return winner, [[v[1], v[0], v[2]] for v in choices]

    return {
        "historic": old,
        "prospective": fresh,
        "decisions": [[paid(n, i) for n in range(3)] for i in range(2)],
    }


def run():
    data = panel()
    data["targeted"] = prices(exceptions(data["events"]))
    return data


if __name__ == "__main__":
    emit(run)
