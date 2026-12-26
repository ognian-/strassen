"""Independent exact path bills for release, waiver and preload in that order."""

from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._warm import options, scan
from ..fortyeight.marks import get
from ..fortyeight.marks import m as trials


def source():
    game = trials.prepare()[1][14]
    return game, get("marks")[-1][1][-1][-1]


def le(s, t):
    return s[0] <= t[0] and s[1] <= t[1] and s[2] <= t[2] and s[3] <= t[3]


def compact(L):
    P = []
    for q in L:
        if not any(le(q, v) for v in P):
            P = [v for v in P if not le(v, q)] + [q]
    return tuple(sorted(P))


def merge(P, Q):
    return compact(P + Q)


def post(L, t):
    return tuple(tuple(i + j for i, j in zip(q, t, strict=True)) for q in L)


def lose(S, T):
    a, e, f, L, _ = S
    b, g, h, P, _ = T
    return a <= b and e <= g and not f & ~h and all(any(le(q, v) for v in P) for q in L)


def add(P, item):
    if not any(lose(q, item) for q in P):
        P[:] = [q for q in P if not lose(item, q)]
        P.append(item)


def fork(P, Q):
    R = []
    for a, e, f, L, K in P:
        for b, g, h, W, Y in Q:
            if a + b <= 6:
                add(R, (a + b, e + g, f | h, merge(L, W), K + Y))
    return R


def measure(game, word):
    # scan starts with the raw 162 observations, checks whole terminal
    # sets and replays quota and certificate updates on every branch.
    (b, a, e, M, E), T = scan(game, word)
    edits = {tuple(p): (x, warm, k, t, u) for p, x, warm, k, t, u in E}
    assert len(edits) == len(E)
    marks = dict(M)
    fees = {}
    scope = 0
    bit = game[0][1]
    memory = {}
    for path, (d, used, x, reset, k) in T.items():
        prev = path[:-1]
        while prev and prev not in T:
            prev = prev[:-1]
        if path:
            warm = T[prev][-1]
            cap = fees[prev]
            omitted = memory[prev]
        else:
            warm = 1
            cap = (0, 0, 0, 0)
            omitted = False
        need = bool(x & bit) + 2 * bool(x & (bit >> 1))
        load = need | k
        r = int(bool(need) and not k)
        p = (k & ~(warm | need)).bit_count()
        w = int(omitted and not need & 2)
        memory[path] = omitted or not need & 2
        code = r + 2 * w + 4 * bool(p)
        if code:
            assert edits[path] == (x, warm, k, code, r + w + p)
            scope |= code << (3 if any(i < 0 for i in path) else 0)
        else:
            assert path not in edits
        h = (
            x.bit_count()
            + bool(load)
            + (load & ~warm).bit_count()
            + marks.get(path, 0).bit_count()
        )
        fees[path] = tuple(i + j for i, j in zip(cap, (h, r, w, p), strict=True))
    assert max(x[0] for x in fees.values()) == b <= 18
    return (a, e, scope, compact(fees.values()), tuple(word)), T


def lines(A):
    return sorted([n, m, code, list(map(list, L)), list(w)] for n, m, code, L, w in A)


def compile_game(tmp, cpp, extra=()):
    tmp = Path(tmp)
    head = (
        Path(trials.prior.__file__)
        .with_suffix(".cpp")
        .read_text()
        .split("int main()")[0]
    )
    (tmp / "base_marks.hpp").write_text(head)
    old = Path(__file__).parents[1] / "fiftythree" / "renewals.cpp"
    (tmp / "thermal.hpp").write_text(old.read_text().split("int main()")[0])
    path = tmp / cpp
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "-I",
            tmp,
            *extra,
            Path(__file__).with_name(cpp + ".cpp"),
            "-o",
            path,
        ]
    )
    return path


def unrestricted(game):
    with TemporaryDirectory() as d:
        path = compile_game(d, "changes")
        data = check_output([path], text=True, input=trials.encode([game]) + "\n")
    return parse(game, data)


def parse(game, data):
    head, *rows = data.splitlines()
    out = []
    for row in rows:
        a, e, f, n, *parts = map(int, row.split())
        L = tuple(sorted(tuple(parts[j : j + 4]) for j in range(0, n * 4, 4)))
        q, _ = measure(game, parts[n * 4 :])
        assert q[:4] == (a, e, f, L)
        out.append(q)
    return list(map(int, head.split())), lines(out)


def inherited(game, seq):
    states, bit, _ = game[0]
    control, _T = measure(game, seq)
    assert control[:2] == (6, 0)
    it = iter(seq)
    choices = []

    def split(S, x):
        C = Counter()
        for i in S:
            C[(x & states[i]).bit_count()] |= 1 << i
        return C

    def build(s, path, d):
        a = next(it)
        j = len(choices)
        choices.append(None)
        if a == 0:
            L = []
        elif a == -2:
            L = [(-2, tuple(build(s, path + (-1 - k,), d) for k in range(2)))]
        else:
            x = a >> 2
            S = [i for i in range(len(states)) if s >> i & 1]
            allowed = bit >> 1
            for i in S:
                allowed |= states[i] ^ states[S[0]]
            B = split(S, x)
            H = {B[y]: build(B[y], path + (y,), d - 1) for y in sorted(B)}
            L = []
            for z in range(1, 1024):
                if z & ~allowed:
                    continue
                W = split(S, z)
                if set(W.values()) == set(H):
                    L.append((z, tuple(H[W[v]] for v in sorted(W))))
            assert x in dict(L)
        choices[j] = (d, any(i < 0 for i in path), a, L)
        return j

    build((1 << len(states)) - 1, (), 4)
    assert next(it, None) is None
    return choices


def preserved(game, seq, mode):
    choices = inherited(game, seq)
    bit = game[0][1]

    @cache
    def visit(j, warm, cert, due, used, h):
        d, late, a, L = choices[j]
        if not a:
            return [(0, 0, 0, ((0, 0, 0, 0),), (0,))]
        if a == -2:
            one, two = L[0][1]
            return [
                (m, u, f, V, (-2,) + w)
                for m, u, f, V, w in fork(
                    visit(one, warm, cert, due, used, h),
                    visit(two, warm, cert, due, used, h),
                )
            ]
        best = []
        original = a >> 2
        for x, B in L:
            if x != original and (
                mode == "fixed" or mode == "drop" and x != original & ~(bit >> 1)
            ):
                continue
            reset = bool(used & x)
            if d >= 3 and reset:
                continue
            for k in range(4):
                price, marked, e, f, c, r = options(
                    x, warm, cert, due, reset, d, bit, k, 0
                )
                if price > h:
                    continue
                shift = (price, f & 1, f >> 1 & 1, e - (f & 1) - (f >> 1 & 1))
                V = [(marked.bit_count(), e, f << (3 if late else 0), (), (4 * x + k,))]
                for z in B:
                    side = visit(z, k, c, r, x if reset else used | x, h - price)
                    V = fork(V, side)
                    if not V:
                        break
                for m, u, g, Y, w in V:
                    add(best, (m, u, g, post(Y, shift), w))
        return best

    Q = visit(0, 1, 0, 3, 0, 18)
    count = visit.cache_info().currsize
    visit.cache_clear()
    for z in Q:
        assert measure(game, z[4])[0] == z
    return [count, sum(len(r) for d, s, a, r in choices if a > 0)], lines(Q)
