"""One mark on the span-seven side with the fourth pair removed."""

from ._central import candidates
from ._sevenside import points


def run(times, inputs):
    logs = []
    for kind, A, s, t in candidates():
        a, b, j = points(kind, A, s, t)
        logs.append(
            {
                "kind": kind,
                "A": A,
                "s": str(s),
                "t": str(t),
                "checked": j,
                "generic": a,
                "points": b,
            }
        )
    return logs
