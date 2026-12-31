"""LX. Smooth projection and finite-horizon transport on literal strips."""

from math import pi

import numpy as np

from .measured import TICKS, phase, save


def path(n, cycles, centred=False):
    """Endpoint is row i of each cycle taking column i+1, fixed otherwise."""
    G = np.eye(n, dtype=complex)
    phi = np.zeros(n)
    for c in cycles:
        t = np.arange(len(c))
        G[np.ix_(c, c)] = np.exp(2j * pi * np.outer(t, t) / len(t)) / np.sqrt(len(t))
        phi[c] = 2 * pi * (t - (len(c) * (2 * t >= len(c)) if centred else 0)) / len(t)

    def at(s):
        A = G * np.exp(1j * s * phi)
        return A @ G.conj().T, (A * (1j * phi)) @ G.conj().T

    return at


def perm_cycles(P):
    used = set()
    cycles = []
    for i in range(len(P)):
        if i not in used:
            v = i
            c = []
            while v not in used:
                c.append(v)
                used.add(v)
                v = P[v]
            assert v == i
            if len(c) > 1:
                cycles.append(c)
    return cycles


def adjoint(U, A):
    return U @ A @ U.conj().T


def smooth(s):
    """Flat endpoints with strict interpolation on the interior of (-1,1)."""
    t = (s + 1) / 2
    arg = 1 / t - 1 / (1 - t)
    y = 1 / (1 + np.exp(np.clip(arg, -500, 500)))
    return y, y * (1 - y) * (0.5 / t**2 + 0.5 / (1 - t) ** 2)


def quadrature(n):
    x, w = np.polynomial.legendre.leggauss(n)
    return [(u, d, b) for t, b in zip(x, w, strict=True) for u, d in [smooth(t)]]


def native(n=96):
    gap = energy = err = 0.0
    I = np.eye(2)
    flip = I[::-1]
    Q = np.diag([0, 1])
    for s, ds, w in quadrature(n):
        c, v = np.cos(s * pi / 2), np.sin(s * pi / 2)
        P = np.array([[v * v, 1j * c * v], [-1j * c * v, c * c]])
        err = max(err, np.max(abs(P @ P - P)), np.max(abs(flip @ P @ flip + P - I)))
        gap += 2 * w * np.trace(P @ Q - P @ Q @ P @ Q).real
        energy += w * 2 * (pi / 2 * ds) ** 2
    assert err < 1e-12
    return {
        "order_gap_per_epsilon": round(gap, 9),
        "energy_times_epsilon": round(energy, 9),
    }


def chain(P, Q):
    # Literal specializations for one active pair of dated masks,
    # one vertex for each active direction, kept apart.
    I = np.eye(len(P))
    A, B = I - P, I - Q
    aug = np.hstack((A, B))
    top = np.vstack((-B, A))
    return aug, top


def literal(U, S, T):
    aug, top = chain(*S)
    aug2, top2 = chain(*T)
    block = np.kron(np.eye(2), U)
    failures = [aug @ top, U @ aug - aug2 @ block, block @ top - top2 @ U]
    # In the polar multiplication test the same scalar transform acts
    # coefficientwise. Check actual independent products, including e1 e2 e4.
    from ..lvi_pilot.transport import E, mul

    P, Q = S
    x, y = T
    L, R = E[1], E[2]
    xp, yp = mul(L, R), mul(R, L)
    assert xp != yp
    assert mul(xp, E[4]) != mul(L, mul(R, E[4]))
    for h, k in [(xp, P @ Q), (yp, Q @ P)]:
        failures.append(np.kron(h, adjoint(U, k)) - np.kron(h, x @ y))
    return max(np.max(abs(x)) for x in failures)


def repair(p, r, centred=False, points=14):
    a = phase(p)[0]
    h = TICKS // 2
    starts = [(j * a) % TICKS for j in range(r + 2)]
    endpoints = sorted(starts + [(s + h) % TICKS for s in starts])
    N = len(endpoints)
    assert N == 2 * r + 4
    eps = min(
        [endpoints[j + 1] - endpoints[j] for j in range(N - 1)]
        + [TICKS - endpoints[-1]]
    ) / (4 * TICKS)
    skip = lambda x: [i for i, e in enumerate(endpoints) if (e - x) % h != 0]
    k1 = path(N, [skip(0)], centred)
    k2 = path(N, [skip(starts[-1])], centred)
    target = k2(1)[0].conj().T @ k1(1)[0]
    C = path(N, perm_cycles(np.argmax(abs(target), axis=1)))
    assert np.max(abs(C(1)[0] - target)) < 1e-11
    I = np.eye(N)
    F = np.roll(I, N // 2, axis=1)
    # Left limits at every endpoint. Rows 1..r are the shared algebra.
    D = np.array([[float(0 < (e - s) % TICKS <= h) for e in endpoints] for s in starts])
    diagonal = I * D[:, None, :]
    test = [(0.5, 0, 0)] + quadrature(points)
    l1 = l2 = energy = op = next_comm = native_failure = err = 0.0
    for s, ds, t in test:
        A, dA = k1(s)
        B, dB = k2(s)
        R, dR = C(s)
        W = B @ R @ A.conj().T
        dW = (dB @ R + B @ dR) @ A.conj().T + B @ R @ dA.conj().T
        u = np.linalg.svd(W - I, compute_uv=False)
        op = max(op, u.max())
        l1 += t * u.sum()
        l2 += t * (u @ u)
        energy += t * (ds**2) * np.vdot(dW, dW).real
        v = adjoint(A, diagonal[1:])
        x = adjoint(B, diagonal[:-1])
        # Every generating projection at each sampled tuple.
        err = max(
            err,
            np.max(abs(adjoint(W, v[:-1]) - x[1:])),
            np.max(abs(F @ W - W @ F)),
            np.max(abs(x @ x - x)),
            np.max(abs(x @ F + F @ x - F)),
        )
        if s == 0.5:
            assert u.max() > 1 / (3 * pi)
            if r >= 2:
                err = max(err, literal(W, v[:2], x[1:3]))
        native_failure = max(native_failure, np.max(abs(v[:-1] - x[1:])))
        after = adjoint(W, v[-1])
        next_comm = max(next_comm, np.linalg.norm(x[0] @ after - after @ x[0], ord=2))
    assert err < 1e-10
    return {
        k: round(z, 9)
        for k, z in {
            "eps": eps,
            "op": op,
            "l1_per_eps": l1,
            "l2sq_per_eps": l2,
            "derivative_energy_times_eps": energy,
            "next_date_commutator": next_comm,
            "native_failure": native_failure,
        }.items()
    }


if __name__ == "__main__":
    save(
        {
            "native": native(),
            "profiles": {
                f"{p}/{r}": {"upper": repair(p, r), "centred": repair(p, r, True)}
                for p in (5, 41)
                for r in (1, 2, 4, 8, 16, 32)
            },
        }
    )
