"""Independent third-order points of the proposed response-fee law."""

from ._serial import compose, graph


def run(times, inputs):
    # Units of 1/120 include the peak and both ends of the proposed interval.
    U = 120
    G = graph(3, True)
    H = graph(0, True)
    tests = []
    for d in range(30, 41):
        q = min((4 * d - U) // 2, U - 3 * d)
        for t in range(q + 1):
            P = (16 * U + t, 10 * U + 2 * t, 12 * U)
            _, S, B, _ = compose(G, H, P, d, unit=U)
            assert S[-1] == 137 * U + 2 * t and B[-1] == 137 * U + 3 * t
            tests.append((d, t, S[-1], B[-1]))
    return {"unit": U, "states": len(G[0]), "points": tests}
