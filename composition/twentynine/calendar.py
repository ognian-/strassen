"""Last-answer calendars and on-time hits for the two traversal regimes."""

from itertools import product

from ..twentyeight import execution as e
from .common import old


def policy(r, a, b):
    s = []
    i = 0
    while i < 24:
        s.append(i)
        i += a if r["batches"][i][-1] else b
    return s


def run(times, inputs):
    panel = old("execution")
    H = range(18, 25)

    def cost(r, s, h, fee):
        z = e.score(r, s, h)
        return z[0] + fee * z[5]

    chosen = {}
    for fee in (0, 1, 4):

        def train(pair):
            return sum(
                cost(r, policy(r, *pair), h, fee) for r in panel["streams"] for h in H
            )

        chosen[fee] = min(product((1, 2, 4, 8, 24), repeat=2), key=train)
    table = e.get("calibration", e.x.ARCHIVE)
    g, roots, _ = e.x.graph()
    seen = set()
    streams = []
    j = 1
    for v in panel["streams"]:
        a, b, _ = v["groups"]
        r = e.stream(
            29000 + j, a, b, v["width"], g, roots, table, seen, times.setdefault(j, {})
        )
        streams.append(r)
        j += 1
    results = []
    for fee, pair in chosen.items():
        for key in ["react", "0/0/0", "mean/0/0/0", f"1/{fee}/0", f"mean/1/{fee}/0"]:
            rows = []
            for r in streams:
                s = policy(r, *pair) if key == "react" else panel["policies"][key]
                rows.append(
                    [
                        sum(k in s for k in r["switches"]),
                        s,
                        [cost(r, s, h, fee) for h in H],
                    ]
                )
            results.append(
                [
                    fee,
                    key,
                    sum(v[0] for v in rows),
                    [sum(c) for c in zip(*(v[2] for v in rows))],
                    rows,
                ]
            )
    return dict(chosen=chosen, streams=streams, results=results)
