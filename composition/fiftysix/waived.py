"""One private interrogation deadline, two waived labels at a time."""

from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ._datescope import books, instance, replay


def witness(rows, omitted, deadline, path):
    nodes = iter(path)

    def visit(now, honest, remaining):
        i = next(nodes)
        if i == -1:
            assert all(b & omitted or b.bit_count() > 1 for b, x in honest)
        elif i < 0:
            assert all(b >> (-2 - i) & 1 for b, x in now)
        else:
            assert remaining > 0
            for y in 1, 0:
                visit(
                    {r for r in now if (r[1] >> i & 1) == y} | honest,
                    {r for r in honest if (r[1] >> i & 1) == y},
                    remaining - 1,
                )

    visit(set(rows), set(rows), deadline)
    assert not list(nodes)


def group(path, V, A, probes):
    rows, n = instance(V, A, extra=len(A) == 4)
    request = [f"{len(rows)} {n} {max(x for b, x in rows).bit_length()}"]
    request.append("20" if n in (6, 14) else "14")
    request.extend(f"{x} {b}" for b, x in rows)
    request.extend(map(str, probes))
    out = iter(
        check_output(
            [str(path)], input="\n".join(request) + "\n", text=True
        ).splitlines()
    )
    data = []
    for t in probes:
        h, count, *waivers = map(int, next(out).split())
        assert h == t and count == len(waivers)
        checks = list(map(int, next(out).split()))
        path = []
        if count:
            path = list(map(int, next(out).split()))
            witness(rows, waivers[0], h, path)
        data.append([h, waivers, checks, path])
    assert not list(out)
    return data


def repair(V, A, T):
    rows, n = instance(V, A)
    assert n == 6
    allowed = [
        sum(1 << j for j, (b, x) in enumerate(rows) if b >> i & 1) for i in range(n)
    ]
    tests = [
        sum(1 << j for j, (b, x) in enumerate(rows) if x >> i & 1) for i in range(28)
    ]
    all_rows = (1 << len(rows)) - 1
    leaves = []

    def scan(i, d, X, U):
        k, l, r = T[i]
        if k < 0:
            leaves.append((d, X, U, i, l))
            return
        y = tests[k]
        scan(l, d + 1, (X & ~y) | U, U & ~y)
        scan(r, d + 1, (X & y) | U, U & y)

    scan(0, 0, all_rows, all_rows)
    assert [max(d for d, x, u, i, j in leaves if j == a and u) for a in range(n)] == [
        12,
        12,
        11,
        12,
        11,
        11,
    ]
    tries = []
    for depth in range(1, 5):
        cut = 12 - depth
        for short in combinations((0, 1, 3), 2):

            @cache
            def change(x, u, t, short=short):
                for i in range(6):
                    if (t or not u or i in short) and not x & ~allowed[i]:
                        return (-1, i, 0)
                if not t:
                    return None
                done = set()
                for k, yes in enumerate(tests):
                    a, b = x & ~yes, x & yes
                    if not a or not b or a in done:
                        continue
                    done.update([a, b])
                    left = change(a | u, a & u, t - 1)
                    if left is not None:
                        right = change(b | u, b & u, t - 1)
                        if right is not None:
                            return (k, left, right)
                return None

            edits = {}

            def frozen(i, d, x, u, cut=cut, short=short, change=change, edits=edits):
                k, l, r = T[i]
                if k < 0:
                    return True, False
                y = tests[k]
                if d == cut:
                    # No restrictions on replies already damaged. A clean
                    # branch ending at depth 12 needs a four-bit action.
                    if not u:
                        return True, False
                    w = change(x, u, 12 - d)
                    if w is None:
                        return False, i
                    edits[i] = w
                    return True, False
                ok, why = frozen(l, d + 1, (x & ~y) | u, u & ~y)
                if not ok:
                    return False, why
                return frozen(r, d + 1, (x & y) | u, u & y)

            ok, why = frozen(0, 0, all_rows, all_rows)
            tries.append([cut, short, ok, why, change.cache_info().currsize])
            change.cache_clear()
            if ok:
                tree = [list(z) for z in T]

                def install(i, node, tree=tree):
                    k, l, r = node
                    if k < 0:
                        tree[i] = list(node)
                        return
                    j = len(tree)
                    tree[i] = [k, j, j + 1]
                    tree.extend([None, None])
                    install(j, l)
                    install(j + 1, r)

                for i, node in edits.items():
                    install(i, node)
                p = [4 if i in short else 5 for i in range(6)]
                check = []
                for b in (-1, 3):
                    book = books(p, [4] * 6, b)
                    check.append([book, replay(V, A, tree, book, b)])
                    assert check[-1][1][0] == 16
                return [tries, edits, check]
    return [tries, {}, []]


def run(times, inputs):
    src = Path(__file__).with_name("_waived.cpp")
    with TemporaryDirectory() as loc:
        path = Path(loc) / "waived"
        check_output(
            ["g++", "-std=c++20", "-O2", "-march=native", str(src), "-o", str(path)]
        )
        cases = list(games())
        results = [
            [shape, group(path, V, A, deadlines)]
            for (shape, A, V, T), deadlines in zip(
                cases, [(7, 8), (8, 9), (1, 2, 3, 4), (1, 2, 3, 5)], strict=True
            )
        ]
        return {
            "truth": results,
            "repair": repair(cases[1][2], cases[1][1], cases[1][3]),
        }
