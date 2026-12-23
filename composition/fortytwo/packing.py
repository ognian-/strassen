from .common import get


def run(times, inputs):
    out = []
    for panel in get("packing"):
        for k, i, g, second, _, _, terminal, billed in panel:
            t = int(g[0][1] != 0)
            a, b = g
            ok = [j for j in (0, 1) if g[j][2] is not None]
            best = min((g[j][2], j) for j in ok) if ok else None
            first = t if t in ok or not ok else 1 - t
            # One test per inspected branch and a tick for fallback.
            out.append(
                [
                    k,
                    i,
                    t,
                    ok,
                    best,
                    terminal,
                    2 + (best[0] if ok else 1 + terminal),
                    1 + int(t not in ok) + (g[first][2] if ok else 1 + terminal),
                    [h[3] for h in g],
                ]
            )
    return out
