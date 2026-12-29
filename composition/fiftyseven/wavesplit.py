"""After unmasking, allocate the observed gain to the two orthogonal projections."""

from math import ceil, fsum

from ..fortyseven.common import get

REQUIRES = ("wavekey", "waveinside")


def cap(a, gamma):
    # The single-date predictor is wheel times a first difference of a
    # primitive. Charge the worst oscillation in an arc even when sparse.
    C = sum(1 + 2 * ceil(float(v)) for v in gamma)
    return fsum(
        8 * r * (15 * C * r) ** 2 / (64 * (2 * r - 1) ** 6) for r in range(a, a + 256)
    )


def run(times, inputs):
    panel = get("waveinside", inputs)
    key = get("wavekey", inputs)
    result = []
    for name, row in panel["panels"].items():
        scale, _origin, target = name.split("/")
        if target == "triple":
            continue
        ledger = []
        for a, reading in zip((5632, 6400), row["scores"], strict=True):
            f = key["fixed" if scale == "fixed" else str(a)]["panels"]["zero"]
            A, B, C, D = reading["arc"][0][:4]
            x, y, z, t = reading["residue"][0][:4]
            gain = 2 * B - C
            fine = 2 * y - z
            assert abs((B - y) - (D - t)) < 1e-8
            assert A >= x and C >= z
            if target != "cumulative":
                assert z < cap(a, f)
            ledger.append(
                [
                    a,
                    [B / C, y / z],
                    [gain, fine, 1 - fine / gain],
                    z / C,
                    cap(a, f) if target != "cumulative" else None,
                ]
            )
        result.append([name, ledger])
    return result
