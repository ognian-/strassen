"""Marked and cyclic ray tests on the same three menus at fifteen steps."""

from collections import Counter
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftyfive._motionmenus import dual
from ..fiftyfive.motionlarger import conflict
from ..fortyseven.common import past
from ..liv_pilot.punctures import cells, ray_reader

THREE = [
    [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        26,
        27,
        28,
        29,
        30,
        31,
        32,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        51,
        52,
        53,
        54,
        56,
        57,
        58,
        59,
        65,
        66,
        76,
        101,
        109,
        115,
        116,
        126,
    ],
    [
        55,
        56,
        57,
        58,
        59,
        60,
        61,
        62,
        63,
        64,
        65,
        66,
        80,
        81,
        82,
        83,
        84,
        85,
        86,
        87,
        88,
        89,
        90,
        91,
        105,
        106,
        107,
        108,
        109,
        110,
        111,
        112,
        113,
        114,
        115,
        116,
        130,
        131,
        132,
        133,
        134,
        135,
        136,
        137,
        138,
        139,
        140,
        141,
    ],
    [
        1,
        2,
        3,
        4,
        26,
        27,
        28,
        29,
        31,
        32,
        33,
        34,
        51,
        52,
        53,
        54,
        55,
        56,
        57,
        58,
        76,
        77,
        78,
        79,
        80,
        81,
        82,
        83,
        84,
        101,
        102,
        103,
        104,
        105,
        106,
        107,
        108,
        109,
        115,
        126,
        127,
        128,
        129,
        130,
        131,
        132,
        133,
        134,
    ],
]
FOUR = [
    [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        26,
        27,
        28,
        29,
        30,
        31,
        32,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        51,
        52,
        53,
        54,
        55,
        56,
        57,
        58,
        59,
        60,
        61,
        62,
        63,
        64,
        65,
        66,
    ],
    [
        51,
        52,
        53,
        54,
        55,
        56,
        57,
        58,
        59,
        60,
        61,
        62,
        63,
        64,
        65,
        66,
        76,
        77,
        78,
        79,
        80,
        81,
        82,
        83,
        84,
        85,
        86,
        87,
        88,
        89,
        90,
        91,
        126,
        127,
        128,
        129,
        130,
        131,
        132,
        133,
        134,
        135,
        136,
        137,
        138,
        139,
        140,
        141,
    ],
    [
        26,
        27,
        28,
        29,
        30,
        31,
        32,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        101,
        102,
        103,
        104,
        105,
        106,
        107,
        108,
        109,
        110,
        111,
        112,
        113,
        114,
        115,
        116,
        126,
        127,
        128,
        129,
        130,
        131,
        132,
        133,
        134,
        135,
        136,
        137,
        138,
        139,
        140,
        141,
    ],
    [
        1,
        2,
        3,
        4,
        6,
        7,
        8,
        26,
        27,
        28,
        29,
        31,
        32,
        33,
        51,
        52,
        53,
        54,
        56,
        57,
        58,
        76,
        77,
        78,
        79,
        81,
        82,
        83,
        101,
        102,
        103,
        104,
        106,
        107,
        108,
        126,
        127,
        128,
        129,
        131,
        132,
        133,
    ],
]


def build(tmp):
    source = Path(__file__).with_name("_trianglebank.c")
    exe = Path(tmp) / "trianglebank"
    execute(
        [
            "cc",
            "-std=c99",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            str(source),
            "-o",
            str(exe),
        ],
        check=True,
    )
    return exe


def steps(edges):
    return [
        ((1, 0), (0, 1), (-1, -1)).index((a - x, b - y)) for (x, y), (a, b) in edges
    ]


def feeds(n, bank):
    G = dual(n)
    E = sorted(G)
    F = list(cells(n))
    T = {i: [] for i, (*_, r, _) in enumerate(F, 1) if r < n}
    vertices = {(0, 0): 0}
    out = [n, len(E)]
    for j, (e, k) in enumerate(zip(E, steps(E), strict=True)):
        out.extend(
            [
                vertices.setdefault(e[0], len(vertices)),
                k,
                vertices.setdefault(e[1], len(vertices)),
            ]
        )
        for i in G[e]:
            if i in T:
                T[i].append(j)
    assert len(E) <= 240 and len(vertices) <= 91
    for t in T.values():
        assert len(t) == 3
        out.extend(t)
    for B in bank:
        out.append(len(B))
        for panel in B:
            assert len(panel) == len(set(panel)) <= 3 * (n - 1) ** 2 and set(
                panel
            ) <= set(T)
            out.extend(int(i in panel) for i in T)
            read = ray_reader(n, [F[i - 1][0] for i in panel])
            for e in E:
                w = read((e,))
                out.append(len(w))
                out.extend(w)
    return E, list(T), " ".join(map(str, out))


def census(exe, n, bank):
    E, T, C = feeds(n, bank)
    L = iter(check_output([str(exe)], input=C, text=True).splitlines())

    def numbers():
        return list(map(int, next(L).split()))

    def word():
        idx = numbers()
        return "".join("END"[j] for j in steps([E[i] for i in idx]))

    count = numbers()
    assert count[0] == comb(3 * n, n) * comb(2 * n, n)
    out = {"count": count}
    for f, B in enumerate(bank):
        ambiguous, forced, refused, miss, *traffic = numbers()
        assert sum(traffic) == count[0] and len(traffic) == len(B) + 1
        trial = {
            "ambiguous": ambiguous,
            "forced_tables": forced,
            "failed_tables": refused,
            "failed_singletons": miss,
            "traffic": traffic,
        }
        if refused:
            trial["first_forced"] = [i for i, v in zip(T, numbers(), strict=True) if v]
            trial["first_pairs"] = [[word(), word()] for _ in B]
        D = {}
        failed = []
        for i in T:
            x, y, *v = numbers()
            assert len(v) == len(T) and x > 0 and x == v[T.index(i)]
            if y:
                failed.append(i)
            D[i] = sum(1 << (j - 1) for j, t in zip(T, v, strict=True) if t)
        trial["forced_in_failed"] = failed
        trial["contact"] = sorted(Counter(q.bit_count() for q in D.values()).items())
        if n == 4 and f:
            cert = conflict(D, 27)
            assert cert["tried"] == 15987 and not cert["survivors"]
        out["free" if f else "based"] = trial
    assert next(L, None) is None
    return out


def run(times, inputs):
    result = {"triple": THREE, "four": FOUR}
    with TemporaryDirectory() as tmp:
        exe = build(tmp)
        C = past(55, "motionsummary")
        D = past(55, "motionlarger")
        result["nine"] = census(exe, 3, [C[k]["menus"] for k in ["based", "free"]])
        result["twelve"] = census(exe, 4, [D[k] for k in ["based", "free"]])
        triple = census(exe, 5, [THREE, THREE])
        pivot = census(exe, 5, [FOUR[:3], FOUR])
    for key in ["nine", "twelve"]:
        assert not any(result[key][q]["failed_tables"] for q in ["based", "free"])
    result["same_menus"] = triple
    result["sector_test"] = pivot
    assert (
        not triple["based"]["failed_tables"] and not triple["free"]["failed_singletons"]
    )
    assert triple["free"]["traffic"][-1] == 4368
    assert (
        len(pivot["based"]["forced_in_failed"]) == 54
        and pivot["based"]["failed_singletons"]
    )
    assert not pivot["free"]["failed_tables"]
    return result
