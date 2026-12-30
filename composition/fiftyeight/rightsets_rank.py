"""Independent ten-column lifts and a cancellation-free output lower bound."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyseven.rightsets import read


def stock():
    return [
        (d, tuple((u % 512, u // 512 % 512, u // 512**2) for u in row))
        for d, *row in read("sevenlabels")["packed"]
    ]


def flip(W):
    for i, j in combinations(range(15), 2):
        X, Y = W[i], W[j]
        for r, (a, b) in enumerate(zip(X, Y, strict=True)):
            if a != b:
                continue
            for c, d in ((1, 2), (2, 1)):
                x, y = list(X), list(Y)
                x[(r + c) % 3] ^= Y[(r + c) % 3]
                y[(r + d) % 3] ^= X[(r + d) % 3]
                if all(x) and all(y):
                    H = list(W)
                    H[i], H[j] = tuple(x), tuple(y)
                    yield tuple(sorted(H)), [i, j, r, c]


def catalogue():
    T = read("split", 52)["types"]
    index = {}

    def point(y, z):
        return 1 << index.setdefault((y, z), len(index))

    A = [sum(point(y, z) for x, y, z in row) for _, _, row, _ in T]

    def distance(W):
        s = sum(point(y, z) for x, y, z in W)
        assert s.bit_count() == 15
        return 13 - max((s & v).bit_count() for v in A)

    return T, distance


def layer():
    examples = {}
    counts = Counter()
    _T, distance = catalogue()
    old = {z: d for d, z in stock()}
    for k, W in enumerate(old):
        for t, m in flip(W):
            if t not in old:
                examples.setdefault(t, [k, m])
    for W in examples:
        counts[distance(W)] += 1
    return counts, examples


def lift():
    T, distance = catalogue()
    A = [{(y, z) for x, y, z in row} for _, _, row, _ in T]
    birth = {row: [0, k] for k, (_, row) in enumerate(stock())}
    todo = list(birth)
    for k, W in enumerate(todo):
        for t, m in flip(W):
            if t not in birth:
                birth[t] = [1 + birth[W][0], k, m]
                todo.append(t)

    def outer(y, z):
        return sum(z << (9 * j) for j in range(9) if y >> j & 1)

    def products(W):
        return [outer(y, z) for x, y, z in W]

    def tensor(W):
        f = [0] * 9
        for (x, y, z), M in zip(W, products(W), strict=True):
            for j in range(9):
                if x >> j & 1:
                    f[j] ^= M
        return f

    def normal(A, x):
        for i in sorted(A, reverse=True):
            if x >> i & 1:
                x ^= A[i]
        return x

    def span(P):
        A = {}
        for x in P:
            z = normal(A, x)
            if z:
                A[z.bit_length() - 1] = z
        return A

    target = tensor(todo[0])
    rows = []
    for W in todo[322:]:
        assert tensor(W) == target
        assert len(span(products(W))) == 15
        d = distance(W)
        hits = []
        U = {(y, z) for x, y, z in W}
        for j, V in enumerate(A):
            if len(U & V) != 13 - d:
                continue
            R = span(outer(y, z) for y, z in sorted(U & V))
            Z = [u for u in W if u[1:] not in V]
            assert len(span(normal(R, x) for x in products(Z))) == len(Z)
            want = [normal(R, x) for x in target]
            assert [normal(R, x) for x in tensor(Z)] == want
            a, b = next((x, y) for x, y in combinations(Z, 2) if x[0] != y[0])
            assert normal(R, outer(*a[1:]) ^ outer(*b[1:]))
            hits.append([j, len(span(want))])
        assert hits
        rows.append([d, birth[W], hits, [x + 512 * y + 512**2 * z for x, y, z in W]])
    return rows


@cache
def no_cancel(Z, r):
    a = Z[0]
    if len(Z) == 1:
        return min(r.bit_count() + a.bit_count(), 1 + (r | a).bit_count())
    best = 999
    for z, b in ((1, r), (2, a), (3, r & a)):
        d = b
        while d:
            x, y = r ^ (d if z & 1 else 0), a ^ (d if z & 2 else 0)
            more = no_cancel(Z[1:], d)
            best = min(best, more + 1 + (x | y).bit_count())
            if z != 3:
                best = min(best, more + x.bit_count() + y.bit_count())
            d = (d - 1) & b
    return best


def replay(W, program):
    regs = [None, None]
    moves = Counter()
    targets = [0] * 15
    for s, k, u, v in program:
        moves[s] += 1
        if s in ("x", "y"):
            assert all(t.bit_count() == 1 or (s, t) in regs for t in (u, v))
            regs[k] = (s, u ^ v)
            continue
        if s == "p":
            assert all(
                t.bit_count() == 1 or (a, t) in regs
                for a, t in zip(("x", "y"), W[u][:2], strict=True)
            )
            b = 1 << u
        else:
            assert s == "s" and all(z[0] == "p" for z in regs)
            assert not regs[0][1] & regs[1][1]
            b = regs[0][1] | regs[1][1]
        regs[k] = ("p", b)
        moves["push"] += v.bit_count()
        for i in range(15):
            if b >> i & 1:
                assert not targets[i] & v
                targets[i] |= v
    assert moves["p"] == 15 and targets == [z for x, y, z in W]
    return [dict(moves), sum(moves.values()) - 23]


def lower(W):
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    src = Path(__file__).parents[1] / "fiftysix" / "_twoslots.cpp"
    code = src.read_text().split("int main()")[0]
    # Repeat the original interval lower bound. Increase only the shared
    # prefix bound with the proved no-cancellation loss. Verify that every
    # alternative using an already drained double also pays this higher cost.
    code = code.replace("int pre = 1000;", "int pre=1000,alt=1000;")
    code = code.replace(
        "pre = min(pre, In[i][0][b | z]", "alt = min(alt, In[i][0][b | z]"
    )
    code = code.replace(
        "prefix[i][k] = pre;",
        r"""
        if(i==7 && (k&130)==130 && !(k&49)){
          cout<<k<<" "<<pre<<" "<<alt<<" "<<out[i][k]<<"\n";
          ++pre;
        }
        prefix[i][k]=pre=min(pre,alt);
    """,
    )
    assert "alt = min(alt," in code
    code += r"""
int main(){
auto q=new BestPrice{};q->build(3);
cout<<7+q->best(0,(1<<15)-1,true)<<"\n";
}
"""
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                "-I",
                str(src.parent),
                "-x",
                "c++",
                "-",
                "-o",
                path,
            ],
            input=code.encode(),
        )
        rows = check_output(
            [path], input=" ".join(str(x) for w in W for x in w).encode()
        ).splitlines()
    return [list(map(int, r.split())) for r in rows]


def audit():
    from ..fiftyseven.rightsets_rank import ORDER
    from ..fiftysix.sevenprice import ORDER as old

    V = [W for d, W in stock() if d == 7]
    T = list(ORDER)
    for i, (s, k, u, v) in enumerate(T):
        if s == "p" and u == 13:
            T[i] = s, k, u, 8
        if s == "p" and u == 14:
            T[i] = s, k, u, 0
        if s == "p" and u == 3:
            T[i] = s, k, u, 26
        if s == "p" and u == 10:
            T[i] = s, k, u, 8
        if s == "s" and v == 73:
            T[i] = s, k, u, 65
    B = lower(V[26])
    return {
        "intervals": B,
        "payments": [replay(V[26], T), replay(V[51], old)],
        "orders": [
            no_cancel(o, 201) for o in [(193, 219), (193, 219, 73), (193, 73, 219)]
        ],
    }


def run(times, inputs):
    return {"price": audit(), "flips": lift()}
