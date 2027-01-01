"""Thirteen purchased products can tolerate two losses if decoder gain is free."""

from fractions import Fraction as Q
from itertools import combinations
from math import isqrt

import numpy as np

from ..sixty import broken as b
from .calibrations import save

SEED = {
    3: [
        [
            -74310531136365,
            -997235111428852,
            -35910083606,
            276054673057,
            163812481365,
            -996737999680246,
            -360272835087,
            -80704419720213,
        ],
        [
            -83457594757942,
            546192706826687,
            -545844708579729,
            -629890396023044,
            -83518272680315,
            545885664807405,
            -546240131690932,
            -629805730060109,
        ],
        [
            -164229539910523,
            687782505410266,
            164264156146268,
            -687750805508732,
            -164188736507305,
            -164310016134725,
            -687806028982940,
            -687726067483748,
        ],
        [
            152572363622039,
            -515233442816517,
            514854348627837,
            667967943064058,
            -152615312365837,
            514898960566334,
            -515269869217101,
            -667895642085033,
        ],
        [
            11872011207,
            20466399747,
            114406012091807,
            993434076241313,
            -748913823303226,
            19357444330,
            662667400704260,
            -30569469437,
        ],
        [
            -618540216848101,
            -553609877242910,
            553831224640508,
            -64769426227118,
            618504659941527,
            553691389397166,
            -553782120825608,
            64832041398861,
        ],
    ],
    5: [
        [
            473019762655206,
            525116355831892,
            -473109501479324,
            -525996688759000,
            -473341829596386,
            -472797812209594,
            525331216142947,
            525772626208269,
        ],
        [
            -559669634476396,
            -828715759860372,
            171301605748,
            -245478847282,
            256320151782,
            984687873345725,
            -427859479764,
            174325968582190,
        ],
        [
            -362942444587050,
            -606885180970386,
            362517375605461,
            607078505153862,
            363172618476007,
            362297610349001,
            -607105336565716,
            -606851877345793,
        ],
        [
            214942056344678,
            524471830432225,
            -525748674124169,
            -634285064583797,
            215217804781138,
            525454926128776,
            -524858717229175,
            -634114929693928,
        ],
        [
            -90328554419,
            -133307794007,
            373496394595508,
            927631617234957,
            782651591852815,
            37788316727,
            -622459986568594,
            -222403514322,
        ],
        [
            361176045539145,
            -932496404573093,
            1338092691295,
            727389104975,
            48450897524,
            -809781462523120,
            55772285607,
            586731606014096,
        ],
    ],
    6: [
        [
            358697358250856,
            529186500827761,
            -530966478509630,
            -556212595348765,
            358392138642156,
            531204660682403,
            -528726961707158,
            -556618795400148,
        ],
        [
            -466563848204149,
            -535730185382415,
            534948791346926,
            457319510468908,
            -466119251499096,
            -535354617592019,
            535272973098488,
            457833071189851,
        ],
        [
            640046876158534,
            768335857155111,
            -52361310140,
            64712561994,
            1355987945945,
            855877604683945,
            -1933788527489,
            517173034446977,
        ],
        [
            -634806044719637,
            312056749933700,
            633539900572770,
            -313478970252344,
            634853934760013,
            633441510529887,
            312101791149362,
            313535972766611,
        ],
        [
            136902354506,
            -47364370980,
            766923775229725,
            641738188050040,
            538889655059566,
            -986894256592,
            842375300794447,
            904610951571,
        ],
        [
            559243421417899,
            530953957573305,
            -528222219749696,
            -355409590614479,
            -558824982923490,
            -528659330548140,
            530646664107389,
            355876479352955,
        ],
    ],
}
GRID = 10**30
COEFF = 1 << 42
SCALE = COEFF // b.UNIT


def products(m):
    A = [tuple(GRID * u for u in row) for row in b.purchase(b.I, b.I)]
    for v in SEED[m]:
        assert max(map(abs, v)) < 10**15
        A.append(tuple(121 * t for t in b.apply(v[:4], v[4:])))
    return A


def target(m):
    D = (1, -2, 2, -1) if m == 3 else b.gallery_d(m)
    return b.response(b.I) + b.response(D)


def trial(m):
    A = products(m)
    W = target(m)
    T = b.fixed(m, W)
    masks = list(combinations(range(13), 2))
    H = np.asarray(
        [[a for i, a in enumerate(A) if i not in mask] for mask in masks], dtype=object
    )
    Inv = np.linalg.pinv(H.astype(float) / float(GRID))
    q = (T / b.UNIT) @ Inv
    Z = np.rint(q * COEFF).astype(np.int64)
    g = abs(Z).sum(axis=2)
    assert np.abs(q).max() < 10**5 and g.max() < (1 << 62)
    row_error = (
        abs(Z.astype(object) @ H - T.astype(object) * (SCALE * GRID)) + SCALE * GRID
    )
    top = int((row_error**2).sum(axis=2).max())
    cost = int(g.max())
    assert top * 10**12 < (810 * COEFF * GRID) ** 2
    i, j = map(int, np.unravel_index(g.argmax(), g.shape))
    v = list(map(int, np.rint((Inv[i] @ np.sign(q[i, j])) * 10**10)))
    n = 1 + isqrt(sum(x * x for x in v))
    support = max(abs(b.dot(row, v)) for row in H[i])
    lower = (
        (1000 * (b.dot(list(map(int, T[j])), v) - sum(map(abs, v))) - b.UNIT * n)
        * GRID
        // (b.UNIT * support)
    )
    assert lower > 100000
    return {
        "factor_integers": SEED[m],
        "gain_upper": (cost + COEFF - 1) // COEFF,
        "error_millionths": (10**6 * isqrt(top) + 10**6 + COEFF * GRID - 1)
        // (COEFF * GRID),
        "dual": [masks[i], j, v, int(lower)],
    }


def fourteen(m):
    if m == 3:
        from ..sixty import turnprice as base

        A = b.purchase(b.I, b.I)[:]
        ns = base.frames(4, Q, float)
        for word, c, p, _ in base.SEEDS[4]:
            x = word + [Q(round(float(base.root(word, c).mid) * 10**12), 10**12)]
            n = base.left(x, ns)
            n.pop(p)
            y = [
                (-1) ** k * base.det([v[:k] + v[k + 1 :] for v in n]) for k in range(4)
            ]
            A.append(b.scale(m, b.apply(x, y), 120))
    else:
        A = b.twelve_offer(m, 0)
        A = A[:7] + [b.scale(m, row, 120) for row in A[7:]]
    assert max(map(abs, b.fixed(m, A).ravel())) < 121 * b.UNIT
    return b.receipt(m, A, target(m), 12, 2, False)


def run():
    panel = []
    for m in SEED:
        panel.append([m, trial(m), fourteen(m)])
    return panel


if __name__ == "__main__":
    save(run())
