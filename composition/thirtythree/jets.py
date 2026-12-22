"""Adaptive physical probes on both damaged counts and site exchange."""

from ..thirty.common import earlier
from ..twentynine.signed import jets, w


def stream():
    choices = earlier("jets")["choices"]
    pts = []
    groups_by_pair = {}
    for i, entry in enumerate(choices):
        j = entry["j"]
        order = sorted(
            range(2), key=lambda t: w.terminal_reference(*entry["before"][t], j)
        )
        for d, t in enumerate(order):
            for x in entry["after"][t]:
                exact = [jets.exact(tuple(x), j, p) for p in (2, 3)]
                key = tuple(str(a) for col in exact for a in col[1:3])
                address = j, tuple(sorted(x))
                assert groups_by_pair.setdefault(key, address) == address
                pts.append(
                    (
                        tuple(x),
                        i,
                        d,
                        tuple(str(a) for col in exact for a in col[1:3]),
                        tuple(tuple(str(x) for x in col) for col in exact),
                    )
                )

    groups = {}
    for x, i, d, k, t in pts:
        groups.setdefault(k, []).append([x, i, d])
    out = []
    for k, g in groups.items():
        if len(set((i, d) for _, i, d in g)) <= 1:
            continue
        flags = []
        for bit in (lambda x: 0, lambda x: x[0], lambda x: x):
            flags.append(
                any(bit(x) == bit(y) and d != c for x, i, d in g for y, j, c in g)
            )
        out.append([k, g, flags])
    return out


def run(times, inputs):
    return stream()
