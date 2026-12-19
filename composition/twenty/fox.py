"""Fixed-factor certificates and restricted observations of products."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nineteen import fox as f


def independent(rows):
    out = []
    for row in rows:
        if f.rank(out + [row]) > len(out):
            out.append(row)
    return out


def pencil(times, inputs):
    t, r, rows, _ = f.clock_rows(6)
    a = independent(rows[: 2 * len(r)])
    with TemporaryDirectory() as d:
        result = check_output(
            [f.build(d, "pencil", Path(__file__).parent)],
            input="".join(" ".join(map(str, row)) + "\n" for row in a),
            text=True,
        ).splitlines()
    n, pairs = map(int, result.pop().split())

    def evaluate(m):
        v = [m // 6**i % 6 for i in range(6)]
        return [
            [
                sum(
                    c * (v[i - 1] * (j == k) + v[j - 1] * (i == k and i != j))
                    for (i, j), c in zip(t, row)
                )
                for k in range(1, 7)
            ]
            for row in a
        ]

    drops = []
    for line in result:
        i, j = map(int, line.split())
        drops.append([i, j, f.rank([x + y for x, y in zip(evaluate(i), evaluate(j))])])
    assert len(drops) + pairs == n * (n - 1) // 2
    return dict(height=5, primitive=n, modular=pairs, exceptions=drops)


def columns(jac):
    # Complete pivoting on the approximate solution. This selects only
    # the free coordinates. All checks use the exact Jacobian.
    mat = [list(map(float, row)) for row in jac]
    out = []
    while mat:
        _, i, j = max(
            (abs(x), i, j) for i, row in enumerate(mat) for j, x in enumerate(row) if j not in out
        )
        out.append(j)
        row = mat.pop(i)
        mat = [[x - v[j] * a / row[j] for a, x in zip(row, v)] for v in mat]
    return out


def seven():
    from itertools import combinations_with_replacement as cwr

    t, r, h, ranks = f.clock_rows(7)
    grad = []
    for i in (2, 3):
        ks = f.kernel(h[: i * len(r)])

        def H(v):
            a = [[0] * 7 for _ in range(7)]
            for (i, j), c in zip(t, v):
                a[i - 1][j - 1] = a[j - 1][i - 1] = c * (1 + (i == j))
            return a

        grad.append(f.rank([f.x.evaluate(range(1, 8), H(v)) for v in ks]))
    triples = list(combinations(range(6), 3))
    minors = list(cwr(triples, 2))
    data = []
    for abc in cwr(range(len(ks)), 3):
        hess = H([sum(ks[u][j] for u in abc) for j in range(28)])
        data.append([f.determinant([[hess[i][j] for j in b] for i in a]) for a, b in minors])

    def pivots(data):
        basis = {}
        ids = []
        for j, col in enumerate(zip(*data)):
            v = [a % 1009 for a in col]
            for i, b in basis.items():
                if v[i]:
                    v = [(x - v[i] * y) % 1009 for x, y in zip(v, b)]
            if any(v):
                i = next(i for i, x in enumerate(v) if x)
                k = pow(v[i], -1, 1009)
                basis[i] = [x * k % 1009 for x in v]
                ids.append(j)
                if len(ids) == len(data):
                    break
        return ids

    ids = pivots(data)
    ranks_by_degree = [len(ids)]
    for deg in (4, 5):
        data = []
        for abc in cwr(range(len(ks)), deg):
            hess = H([sum(ks[u][j] for u in abc) for j in range(28)])
            base = [f.determinant([[hess[i][j] for j in b] for i in a]) for a, b in minors]

            # Use just independent cubic generators.
            def monomial(ss):
                v = 1
                for i in ss:
                    v *= abc.count(i)
                return v

            data.append([base[j] * monomial(ss) for ss in cwr(range(6), deg - 3) for j in ids])
        lifted = pivots(data)
        ranks_by_degree.append(len(lifted))
        if len(lifted) == len(data):
            break
    return dict(
        by_degree=ranks_by_degree,
        lifted=lifted,
        radicals=r,
        ranks=ranks,
        gradient=grad,
        dimension=len(ks),
        cubics=56,
        columns=ids,
    )


def run(times, inputs):
    t, r, h, _ = f.clock_rows(6)
    checks = []
    for line in Path(__file__).with_name("fox_seeds.txt").read_text().splitlines():
        a = line.split()
        w = list(map(int, a[:5]))
        y = list(map(f.Q, a[5:]))
        rows = independent(h[:16] + [f.x.evaluate(w, list(zip(*h[16:21])))])
        assert len(rows) == 14
        cols = columns(f.equations(y, t, rows)[1])
        checks.append(dict(weights=w, proof=f.certify(y, t, rows, cols)))
    return dict(scalars=checks, seven=seven())
