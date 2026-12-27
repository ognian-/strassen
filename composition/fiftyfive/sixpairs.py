"""LV. Walk 19 at six releases and exact two-register exclusions."""

from collections import Counter
from time import perf_counter

from ..fiftyfour.common import past
from ..fiftyfour.fivepairs import price
from ..fiftyfour.release import unpack
from ..fiftythree.lift import span, src
from ._peakcheck import exclude, replay
from ._sixlabels import T, census, goal


def run(times, inputs):
    t0 = perf_counter()
    words, records = census()
    assert len(words) == 184
    prev = past(54, "fivepairs")
    near = {tuple(map(tuple, t)) for t, *_ in prev["repairs"]}
    assert len(near) == 48
    lists = [{(y, z) for _, y, z in w} for _, _, w, _ in T]
    baseline = past(54, "release")
    keys = {d[0] for d in baseline["global"]}
    controls = [tuple(unpack(x[4:])) for x in baseline["supports"] if x[0] in keys]
    assert len(controls) == 4
    times["labels"] = perf_counter() - t0
    t1 = perf_counter()
    words.extend(controls)
    scripts, costs = price(words)
    times["prices"] = perf_counter() - t1
    summary = Counter()
    archive = []
    for i, w in enumerate(words):
        S = {(y, z) for x, y, z in w}
        distances = [len(A - S) for A in lists]
        d = min(distances)
        assert src.tensor(w) == goal
        assert len(span(src.outer(y, z) for y, z in S)) == len(w)
        assert (w in near) == (d == 5)
        assert d in ((5, 6) if i < 184 else (0,))
        assert any(min(x.bit_count(), y.bit_count()) > 1 for x, y, z in w)
        p, idx = costs[i]
        summary[d, *p] += 1
        archive.append([d, p, idx, w, [j for j, h in enumerate(distances) if h == d]])
    tt = perf_counter()
    certificates = exclude(words, scripts, costs)
    physical = replay(words, WITNESSES)
    assert [row[1:3] for row in physical] == [[41, 3], [41, 3], [35, 2]]
    times["registers"] = perf_counter() - tt
    return {
        **records,
        "summary": sorted(summary.items()),
        "words": archive,
        "scripts": scripts,
        "excluded": certificates,
        "physical": physical,
    }


WITNESSES = [
    (
        0,
        [
            [
                (9, 1, 8),
                (36, 4, 32),
                (72, 8, 64),
                (74, 2, 72),
                (202, 74, 128),
                (195, 9, 202),
                (260, 4, 256),
                (288, 32, 256),
                (304, 16, 288),
                (52, 260, 304),
                (48, 4, 52),
                (54, 2, 52),
                (432, 128, 304),
            ],
            [
                (6, 2, 4),
                (48, 16, 32),
                (65, 1, 64),
                (144, 16, 128),
                (146, 2, 144),
                (154, 8, 146),
                (26, 128, 154),
                (176, 48, 128),
                (218, 64, 154),
                (320, 64, 256),
                (432, 176, 256),
            ],
            [
                (6, 2, 4),
                (18, 2, 16),
                (34, 2, 32),
                (40, 8, 32),
                (56, 16, 40),
                (72, 8, 64),
                (73, 1, 72),
                (136, 8, 128),
                (146, 18, 128),
                (192, 64, 128),
            ],
        ],
        [
            16,
            17,
            26,
            18,
            21,
            7,
            36,
            8,
            37,
            19,
            12,
            38,
            22,
            6,
            35,
            9,
            14,
            11,
            30,
            20,
            29,
            23,
            10,
            28,
            1,
            27,
            13,
            2,
            31,
            3,
            4,
            0,
            25,
            5,
            33,
            15,
            34,
            32,
            24,
        ],
    ),
    (
        42,
        [
            [
                (9, 1, 8),
                (65, 1, 64),
                (72, 8, 64),
                (193, 65, 128),
                (195, 2, 193),
                (260, 4, 256),
                (288, 32, 256),
                (304, 16, 288),
                (48, 256, 304),
                (52, 4, 48),
                (36, 16, 52),
                (54, 2, 52),
                (432, 128, 304),
            ],
            [
                (6, 2, 4),
                (48, 16, 32),
                (72, 8, 64),
                (129, 1, 128),
                (136, 8, 128),
                (144, 16, 128),
                (146, 2, 144),
                (26, 136, 146),
                (176, 48, 128),
                (193, 64, 129),
                (328, 72, 256),
                (432, 176, 256),
            ],
            [
                (6, 2, 4),
                (34, 2, 32),
                (48, 16, 32),
                (72, 8, 64),
                (73, 1, 72),
                (192, 64, 128),
                (201, 73, 128),
                (203, 2, 201),
                (219, 16, 203),
            ],
        ],
        [
            15,
            23,
            6,
            37,
            7,
            12,
            39,
            5,
            36,
            18,
            19,
            26,
            17,
            20,
            33,
            38,
            8,
            28,
            40,
            9,
            16,
            22,
            35,
            41,
            11,
            30,
            14,
            31,
            21,
            29,
            24,
            10,
            27,
            1,
            3,
            4,
            34,
            13,
            0,
            25,
            2,
            32,
        ],
    ),
    (
        184,
        [
            [
                [6, 2, 4],
                [9, 1, 8],
                [36, 4, 32],
                [260, 4, 256],
                [262, 2, 260],
                [390, 128, 262],
                [3, 1, 2],
                [72, 8, 64],
                [328, 72, 256],
                [192, 64, 128],
                [195, 3, 192],
            ],
            [
                [6, 2, 4],
                [18, 2, 16],
                [26, 8, 18],
                [34, 2, 32],
                [136, 8, 128],
                [48, 16, 32],
                [176, 48, 128],
                [65, 1, 64],
                [193, 65, 128],
                [72, 8, 64],
                [328, 72, 256],
            ],
            [(6, 2, 4), (65, 1, 64), (192, 64, 128), (193, 65, 128), (195, 2, 193)],
        ],
        [
            20,
            21,
            3,
            22,
            4,
            15,
            36,
            5,
            35,
            0,
            37,
            38,
            18,
            19,
            33,
            39,
            12,
            28,
            13,
            34,
            9,
            6,
            10,
            24,
            11,
            1,
            30,
            7,
            8,
            25,
            16,
            17,
            23,
            2,
            32,
            14,
            31,
            29,
            27,
            26,
        ],
    ),
]
