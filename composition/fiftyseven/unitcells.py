"""Two scalar pairs remaining on the marked span eight side."""

from ._central import candidates, inspect

REQUIRES = ("rings",)


def run(times, inputs):
    result = []
    for kind, A, s, t in candidates():
        ordinary, exceptions, n = inspect(kind, A, s, t)
        result.append(
            {
                "kind": kind,
                "pairs": A,
                "s": str(s),
                "t": str(t),
                "checked": n,
                "family": ordinary,
                "points": exceptions,
            }
        )
    return result
