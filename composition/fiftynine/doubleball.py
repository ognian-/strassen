"""Two fresh ball draws using one latent scale, compared to two restarts."""

import json

from .shortbands import LIMITS, probabilities, recover

REQUIRES = ("shortbands",)


def run(times, inputs):
    result = []
    records = json.loads((inputs / "shortbands.json").read_text())["bands"]
    for m, name, k, p, base, _, _ in records:
        h = 2.0 ** (-k)
        both = probabilities(h, m, name, 96)
        # Compare with double miss in the complementary convention.
        miss = [1 - 2 * u + v for u, v in zip(p, both)]
        assert all(u * u < v < u for u, v in zip(p, both))
        direct = recover(h, m, both)
        control = recover(h, m, probabilities(h, m, name, 64))
        common = recover(h, m, [0.73 * x for x in both])
        assert abs(common - direct) < 1e-8
        assert abs(control - direct) < 0.001
        slope = [x * x for x in p]
        best = min(LIMITS, key=lambda s: abs(direct - LIMITS[s]))
        result.append(
            {
                "dimension": m,
                "law": name,
                "k": k,
                "paired": both,
                "independent": slope,
                "coefficient": direct,
                "comparison": control,
                "same_point": base,
                "decision": best,
                "miss": miss,
            }
        )
    return result
