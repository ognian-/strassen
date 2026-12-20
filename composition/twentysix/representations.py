"""Couple the width and IX prefix tests through the common R0 multiplicity."""

from collections import Counter
from itertools import permutations
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_output, run as command
from ..twentyfive.representations import costs, full, LETTERS, batch, row
from .common import get, XXIV, HERE


def complete(table):
    # For every possible stopping mask append an order that strictly
    # improves the odd width bill before insertion when R0 multiplicity <=2.
    result = []
    for mask in range(768):
        if mask & 255 == 255:
            continue
        for p in permutations(i for i in range(8) if not mask >> i & 1):
            s = mask
            d = [-v for v in table[11 * mask + 10]]
            for i in (*p, 10):
                d = [a + b for a, b in zip(d, table[11 * s + i])]
                s |= 1 << i
            worst = d[1] + 2 * max(0, d[2]) + 303 * max(0, max(d[3:8] + d[9:]))
            if worst < 0:
                result.append([mask, p, worst])
                break
        else:
            raise AssertionError(mask)
    return result


def source(before):
    # Share the previous exact integer multiplier checker. For a common
    # pre-edit optimum only weak comparisons against competitors are valid.
    s = (HERE.parent / "twentyfive/prefix.cpp").read_text().split("void construct")[0]
    if before:
        for a, b in [
            ("d[0]++;", ";"),
            ("d[1]++;", ";"),
            ("+ (a == 0 && p[i] < 8)", ""),
            ("d[8] + 1", "d[8]"),
        ]:
            assert a in s
            s = s.replace(a, b)
    s = s.replace("int bound[2] = {1000000, 1000000};", "int bound[2] = {304, 304};")
    s = s.replace("int attempts[2]", "bool width; int attempts[2]")
    s = s.replace(
        "bound[side] = n;",
        """if (width) {
      cout<<side<<" "<<n; for(int z:p) cout<<" "<<z;cout<<"\\n";
    } else bound[side]=n;""",
    )
    return s + (HERE / "joint.inc").read_text()


def run(times, inputs):
    panel = get("common_order", XXIV)["compact"]
    letters = [row(i) for i in range(256)] + [panel["extra"]]
    info = batch(letters)
    table = list(costs([*info[:3], info[2]]))
    ix = list(costs(info))
    pre = [r[:8] + [0] + r[9:] for r in table]
    assert all(r[0] == r[1] for r in table[:11])
    completions = complete(table)

    def trial(w):
        result = full(letters, info, Counter(dict(zip(LETTERS, w))))
        assert all(
            result[f"{m}/1"][-1] > 0 and result[f"{m}/0"][-1] == 0 for m in (2, 3)
        )
        return [sum(w) + 128, w, result]

    old = get("representations")
    assert trial(old["trials"][-1][1])[-1] == old["trials"][-1][-1]
    assert full(letters, info, Counter(dict(panel["base"]))) == old["controls"]
    trials = [trial(w) for w in [[3, 92, 24, 0, 36, 16, 0, 94, 34, 4]]]
    with TemporaryDirectory() as d:
        path = Path(d) / "joint.cpp"
        exe = path.with_suffix("")

        def compile_test(before):
            path.write_text(source(before))
            command(["g++", "-O3", "-std=c++17", path, "-o", exe], check=True)

        def run_order(width, t):
            data = str(int(width)) + "\n" + "\n".join(" ".join(map(str, r)) for r in t)
            return [
                list(map(int, l.split()))
                for l in check_output([exe], input=data, text=True).splitlines()
            ]

        compile_test(True)
        before = run_order(True, pre)
        assert before and all(r[0] == 1 for r in before)
        compile_test(False)
        after = run_order(True, table)
        assert after and all(len(r) == 10 and r[-1] == 5 for r in after)
        bounds = []
        for z in range(3, 6):
            t = [[r[0] + z * r[2], r[1] + z * r[2], 0, *r[3:]] for r in ix]
            bounds.append(run_order(False, t))
    return dict(
        trials=trials,
        before=before,
        after=after,
        completions=completions,
        bounds=bounds,
        lower=128 + min(i + 3 + r[1] for i, t in enumerate(bounds) for r in t),
        controls=[532, 461],
    )
