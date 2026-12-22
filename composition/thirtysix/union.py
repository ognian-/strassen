from ..thirtythree import union
from .common import get


def run(times, inputs):
    z = get("union")["tables"]
    out = union.run(times, inputs, [{tuple(r[0]): r for r in t["records"]} for t in z])
    return [
        [
            t["control"],
            t["trials"],
            [[j, v[-1]] for j, v in enumerate(t["records"]) if len(v) == 9],
        ]
        for t in out
    ]
