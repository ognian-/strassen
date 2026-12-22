from .common import get


def run(times, inputs):
    # A flagged omission uses one transmission slot. Force replay of
    # precisely this symbol. Effective remaining transcript sees old faults.
    out = []
    for z, b, strategies in get("recovery"):
        out.append(
            [
                z,
                b,
                [
                    [
                        min(
                            ([t[0] + extra, i] for i, t in enumerate(q) if t),
                            default=None,
                        )
                        for extra in [0, 1]
                    ]
                    for q in [strategies[:2], strategies[2:]]
                ],
            ]
        )
    return out
