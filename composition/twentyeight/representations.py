"""Preserve all toggles while moving the fixed edit column in the common alphabet."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from subprocess import run as command
from tempfile import TemporaryDirectory

from ..twentyseven.representations import source, tables


def swap(t, index):
    r = list(t)
    h = 3 + index
    r[8], r[h] = r[h], r[8]
    return r


def prefix(before, bound):
    code = source(before).replace(
        "{304, 304}", "{" + str(bound) + ", " + str(bound) + "}"
    )
    code = code.replace(
        "void lower(vector<int> p)", "int edit; void lower(vector<int> p)"
    )
    code = code.replace(
        "hits[i].push_back(3 + x);", "hits[i].push_back(3 + (x==edit?5:x==5?edit:x));"
    )
    code = code.replace("cin>>width;", "cin>>width>>edit;")
    assert "x==edit?" in code
    return code


def compiled(d, code, name):
    src = Path(d) / (name + ".cpp")
    src.write_text(code)
    exe = src.with_suffix("")
    command(["g++", "-O3", src, "-o", exe], check=True)
    return exe


def scan(exe, i, costs, before=False, z=None):
    def lines():
        yield f"1 {i}"
        for r in costs:
            a = swap(r, i)
            if before:
                a[8] = 0
            if z is not None:
                a[0] += z * a[2]
                a[1] += z * a[2]
                a[2] = 0
            yield " ".join(map(str, a))

    return [
        list(map(int, l.split()))
        for l in check_output([exe], input="\n".join(lines()), text=True).splitlines()
    ]


def endings(g, table, i):
    # Dropping the last toggle is always a parity-independent alternative.
    counts = Counter()
    for side, lb, *p in g:
        m = sum(1 << h for h in p[:-1])
        last = p[-1]
        rows = [
            swap(table[11 * x + y], i)
            for x, y in [(m, last), (m | 1 << last, 10), (m, 10)]
        ]
        a = [x + y - z for x, y, z in zip(*rows)]
        gains = tuple(t for k, t in enumerate(a) if k >= 3 and k != 8 and t < 0)
        counts[side, last, a[side] + a[8], a[2], gains] += 1
    return sorted(counts.items())


def certificate(table, i):
    # A completion for every partial mask before insertion when z<=2.
    from itertools import permutations

    t = [swap(r, i) for r in table]
    out = []
    for mask in range(768):
        if mask & 255 == 255:
            continue
        best = None
        for p in permutations(i for i in range(8) if not mask >> i & 1):
            s = mask
            d = [-v for v in t[11 * s + 10]]
            for a in (*p, 10):
                d = [x + y for x, y in zip(d, t[11 * s + a])]
                s |= 1 << a
            gain = max(0, max(d[3:8] + d[9:]))
            diff = d[1] + max(0, 2 * d[2]) + 303 * gain
            best = min(best or (diff, p), (diff, p))
            if diff < 0:
                break
        out.append([mask, *best])
    return out


def run(times, inputs):
    letters, info, (width, ix) = tables()
    out = []
    with TemporaryDirectory() as d:
        before = compiled(d, prefix(True, 304), "pre")
        after = compiled(d, prefix(False, 304), "post")
        for i in range(8):
            w = scan(after, i, width)
            b = scan(before, i, width, True)
            cert = certificate(width, i)
            out.append(
                dict(
                    edit=1 << i,
                    post=w,
                    pre=b,
                    ending=endings(w, width, i),
                    completion=cert,
                )
            )
    return out
