"""Price the closing steps with both the active run and the disturbed windows."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from sympy import Matrix

from . import itinerary as it

UPPER = [
    (7, 13, [6, 7, 8, 0, 1, 10, 9, 2, 8, 1, 0, 1, 8, 7, 8, 1, 2, 1, 9, 2, 0, 1, 2, 1]),
    (
        8,
        11,
        [
            8,
            11,
            10,
            9,
            1,
            0,
            1,
            2,
            1,
            10,
            2,
            3,
            2,
            10,
            1,
            9,
            8,
            9,
            10,
            9,
            11,
            10,
            9,
            1,
            11,
            10,
            12,
            11,
            10,
            2,
            8,
            3,
            9,
            1,
            10,
            2,
            1,
        ],
    ),
    (
        8,
        13,
        [
            8,
            9,
            11,
            10,
            2,
            3,
            2,
            1,
            4,
            2,
            3,
            11,
            10,
            9,
            10,
            11,
            2,
            3,
            1,
            2,
            12,
            4,
            11,
            3,
            10,
            4,
            2,
            10,
            3,
            1,
            2,
            11,
            3,
            2,
        ],
    ),
]


def witness(m, r, word):
    rows = it.setup(m)[3]
    H = list(it.walk(m, rows, word))
    assert max(a for a, *_ in H) == r
    p = list(H[-1][-1])
    home = []
    while p != sorted(p):
        j = next(i for i in range(len(p) - 1) if p[i] > p[i + 1])
        p[j], p[j + 1] = p[j + 1], p[j]
        home.append(j)
    assert len(home) == H[-1][0]
    assert list(it.walk(m, rows, word + home))[-1][0] == 0
    chosen = []
    basis = {}
    for j, (_, v, _, _) in enumerate(H):
        b = sum((a % 2) << i for i, a in enumerate(v))
        while b:
            k = b.bit_length() - 1
            if k not in basis:
                basis[k] = b
                chosen.append(j)
                break
            b ^= basis[k]
    A = Matrix([H[k][1] for k in chosen])
    assert len(chosen) == len(H[0][1]) and abs(A.det(method="domain-ge")) == 1
    return {
        "m": m,
        "cap": r,
        "open": word,
        "return": home,
        "basis": chosen,
        "height": int(max(map(abs, A.inv()))),
    }


def run(times, inputs):
    result = [witness(m, r, w) for m, r, w in UPPER]
    no = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "bound"
        check_call(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_name("_highroute.cpp")),
                "-o",
                str(exe),
            ]
        )
        for m, r, L in [(7, 14, 28), (8, 18, 36)]:
            (answer,) = it.inquiry(m, exe, [(r, 1, L, 10000000)])
            x, mode, y, n, status = answer.split()
            assert [int(x), int(mode), int(y)] == [r, 1, L] and status == "excluded"
            no.append([m, r, L, int(n)])
    return {"witness": result, "excluded": no}
