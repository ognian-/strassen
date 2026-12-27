"""Sharp endpoint exclusions for the leading coefficients of the fourth Hasse panel."""

from math import comb

from ._registercpp import native


def widths():
    z = []
    for n in range(220, 223):
        high = [comb(n + 1, i + 1).bit_length() for i in (3, 9, 26, 89)]
        assert high[0] + 41 < 127 and high[1] + 66 < 127 and high[2] + 119 < 255
        assert high[1] < 62 and high[2] < 126 and high[3] < 254
        gaps = [comb(n, i).bit_length() for i in (3, 9, 26, 89)]
        assert (
            gaps[3] - gaps[2] <= 119
            and gaps[2] - gaps[1] <= 66
            and gaps[1] - gaps[0] <= 41
        )
        z.append([n, high])
    return z


def run(times, inputs):
    z = widths()
    checks = [list(map(int, r.split())) for r in native("fourrow", [])]
    for (n, v), (j, b, a, t) in zip(z, checks, strict=True):
        assert j == n and [a, b] == v[:2] and t > 0
    return {"bits": z, "suffix": checks}
