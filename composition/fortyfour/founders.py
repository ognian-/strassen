"""Price a size threshold fixed on A24 before quoting any A25 family."""

from ..fortythree import founders
from .common import get


def run(times, inputs):
    train = get("founders")["result"]["history"]["rows"]

    def net(rows, h, rate):
        take = [r[-1][0] for r in rows if r[1] <= h]
        return [
            sum(rate * r[1] - r[3] - r[5] for r in take),
            len(take),
            sum(r[1] for r in take),
            sum(r[3] for r in take),
        ]

    policies = [
        (rate, max((net(train, h, rate), h) for h in {0, *(r[1] for r in train)}))
        for rate in (4, 8, 16, 32)
    ]
    test = founders.run(times, inputs, founders.R / "larch3-A25-B25.utnRMJaI/temporal")
    rows = test["result"]["history"]["rows"]
    return dict(
        pins=test["pins"],
        rows=rows,
        prices=[
            [r, h, v, net(rows, h, r), net(rows, 10**9, r)] for r, (v, h) in policies
        ],
    )
