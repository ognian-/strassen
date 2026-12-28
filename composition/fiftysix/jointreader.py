"""One early installation to handle either of two subsequent readings."""

from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from .trianglebank import feeds, steps

SHARED = [
    [
        1,
        2,
        3,
        5,
        6,
        7,
        10,
        11,
        12,
        13,
        14,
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
        76,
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
    ],
    [
        1,
        26,
        51,
        55,
        60,
        61,
        62,
        76,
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
        101,
        102,
        103,
        104,
        105,
        106,
        107,
        108,
        110,
        111,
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
        5,
        6,
        7,
        8,
        9,
        13,
        14,
        15,
        16,
        26,
        27,
        28,
        30,
        31,
        51,
        52,
        53,
        54,
        55,
        56,
        57,
        58,
        59,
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
        101,
        126,
        128,
        129,
        133,
        134,
    ],
]


def read(exe, n, bank):
    edges, sites, data = feeds(n, [bank, bank])
    lines = iter(check_output([str(exe)], input=data, text=True).splitlines())

    def numbers():
        return list(map(int, next(lines).split()))

    def word(x):
        return "".join("END"[j] for j in steps([edges[i] for i in x]))

    count = numbers()
    assert count[0] == comb(3 * n, n) * comb(2 * n, n)
    out = {"count": count}
    for key in ["based", "free"]:
        _, _, refused, _, *traffic = numbers()
        assert sum(traffic) == count[0]
        if refused:
            for _i in range(1 + 2 * len(bank)):
                next(lines)
        for _i in sites:
            next(lines)
        out[key] = traffic
    assert next(lines) == "joint"
    failed, *common = numbers()
    assert sum(common) == count[0]
    out["joint"] = common
    out["failures"] = failed
    if failed:
        pairs = []
        for _ in bank:
            f, *x = numbers()
            pairs.append(["free" if f else "based", word(x[: 3 * n]), word(x[3 * n :])])
        out["witness"] = pairs
    assert next(lines, None) is None
    return out


def run(times, inputs):
    result = {"triple": SHARED}
    source = Path(__file__).with_name("_jointreader.c")
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "jointreader"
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
        result["nine"] = read(exe, 3, past(55, "motionsummary")["free"]["menus"])
        result["twelve"] = read(exe, 4, past(55, "motionlarger")["free"])
        result["fifteen"] = read(exe, 5, SHARED)
    assert not result["fifteen"]["free"][-1] and not result["fifteen"]["based"][-1]
    return result
