"""Fixed price certificates from cutting planes. All indices start at zero."""

from .common import past

EXTRA = {
    119: 68708331820405676041,
    120: 168885246946443728,
    124: 35582095970809372754,
    131: 68728598122882322904,
    141: 68728598122882320849,
}

# Multiplier units are halves. Test against the cheapest adjusted prices.
WEIGHTS = {
    3: {6: 18, 74: 8, 80: 8, 99: 4, 101: 2, 105: 8, 108: 2, 118: 8, 120: 10},
    4: {
        0: 544,
        1: 530,
        6: 1072,
        80: 1026,
        90: 40,
        102: 14,
        105: 8,
        107: 2,
        119: 530,
        120: 502,
        124: 8,
    },
    5: {0: 16, 1: 8, 6: 523, 80: 23, 100: 13, 102: 3, 105: 8, 119: 7},
    6: {0: 38, 1: 24, 6: 542, 80: 42, 100: 14, 105: 8, 119: 26},
    7: {0: 44, 1: 30, 6: 556, 80: 48, 100: 16, 105: 8, 119: 28},
    8: {
        0: 976,
        1: 962,
        6: 1942,
        34: 410,
        80: 1432,
        100: 16,
        105: 8,
        119: 438,
        131: 24,
        141: 18,
    },
}
PARITY = {0: 9, 1: 6, 6: 11, 34: 2, 36: 2, 74: 3, 80: 9, 90: 3, 119: 6, 120: 2}
ODD = [0, 6, 74, 80, 90]


def chosen(ids):
    return {
        1: sorted(ids.index(i) for i in past(30, "variations")["example"]),
        2: sorted(ids.index(i) for i in past(32, "variations")["installs"][0]),
        3: past(51, "banks")["chosen"],
        4: [0, 1, 2, 3, 5, 8, 10, 15, 18, 23, 26, 27, 31, 34],
        5: [0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 15, 16, 18, 26, 27, 31, 34],
        6: [
            0,
            1,
            2,
            3,
            4,
            5,
            7,
            8,
            9,
            10,
            11,
            12,
            13,
            15,
            18,
            23,
            24,
            25,
            26,
            31,
            34,
            37,
        ],
        7: [
            0,
            1,
            2,
            3,
            5,
            7,
            8,
            9,
            10,
            11,
            12,
            13,
            15,
            18,
            22,
            23,
            24,
            25,
            26,
            27,
            28,
            31,
            34,
            37,
            52,
        ],
        8: [
            0,
            1,
            2,
            3,
            5,
            7,
            8,
            9,
            10,
            11,
            12,
            13,
            15,
            18,
            22,
            23,
            24,
            25,
            26,
            27,
            28,
            31,
            34,
            37,
            48,
            49,
            52,
            57,
        ],
    }


def lower(P, M):
    def loads(w):
        return [sum(c * ((M[i] >> j) & 1) for i, c in w.items()) for j in range(len(P))]

    # Five directions and one doubled weight give a direct width bound.
    tri = loads({0: 1, 1: 1, 6: 2, 51: 1, 80: 2})
    assert max(tri) == 2 and M[6].bit_count() == 8
    v = loads(PARITY)
    assert 15 * 21 + sum(max(0, z - 15) for z in v) - 6 * sum(PARITY.values()) == 1
    assert (
        min(PARITY.values()) > 1
        and all(b % 2 for b in loads(dict.fromkeys(ODD, 1)))
        and set(ODD) <= set(PARITY)
    )
    results = []
    for r, W in WEIGHTS.items():
        w = (7 * r + 1) // 2 + int(r == 6)
        change = loads(W)
        adj = sorted(2 * u - v for u, v in zip(P, change))
        assert min(W.values()) > 0 and min(adj) > 0
        value = sum(adj[:w]) + r * sum(W.values())
        assert value % 2 == 0
        results.append([r, w, value // 2, sorted(W.items()), adj[w - 1 : w + 1]])
    return results, [[i, a] for i, a in enumerate(v) if a != 15]
