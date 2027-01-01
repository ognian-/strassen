"""LXI. Native angular transport, a real strip family and a marked heat boundary."""

from fractions import Fraction as Q
from itertools import product

import numpy as np

from ..lvi_pilot.transport import B, E, act, mul
from .aperture import output


def slots(theta, w):
    """Inactive entire orbits for the reference and the shifted aperture."""
    reference = set(range(w))
    shifted = {(theta + j) % 12 for j in range(w)}
    return {i for i in range(4) if not ({i, i + 4, i + 8} & (reference | shifted))}


def active(theta, w, x):
    return int((x - theta) % 12 < w)


def records(theta, w):
    length = [
        sum(
            not any(active(theta, w, x + 4 * j) for j in range(k + 1))
            for x in range(12)
        )
        for k in range(9)
    ]
    traces = []
    for r in range(1, 9):
        counts = [0] * 3
        for x in range(12):
            masks = [
                any(active(theta, w, x + 4 * (j + k)) for j in range(r))
                for k in range(2)
            ]
            counts[sum(masks)] += 1
        z = 8 * counts[0] + 2 * counts[1] + counts[2]
        assert z == 12 + 2 * length[r - 1] + 5 * length[r]
        traces.append(Q(z, 12))
    return {"runs": length, "commutant": traces}


def table():
    # Keep both the actual left multiplications and the actual internal products.
    return np.array([[mul(x, y) for y in E] for x in E], dtype=int).transpose(0, 2, 1)


def rotation(n):
    return np.roll(np.eye(n, dtype=int), -1, axis=0)


def fibres():
    lhs = table()
    I = np.eye(8, dtype=int)
    omega = lhs[4] @ lhs[5] @ lhs[6] @ lhs[7]
    P = (I + omega) // 2
    assert np.array_equal(P, np.diag([1] * 4 + [0] * 4))
    assert np.array_equal(P @ P, P)
    assert np.all(P @ lhs[1:4] == lhs[1:4] @ P)
    assert all(np.any(P @ f != f @ P) for f in lhs[4:])
    frame = np.array([act(B, x) for x in E], dtype=int).T
    rival = frame @ omega @ frame.T
    assert np.array_equal(rival, np.diag([1, 1, -1, -1, 1, 1, -1, -1]))
    for U in (omega, rival, frame):
        expected = np.einsum("mn,inj->imj", U, lhs)
        actual = np.einsum("ki,kmn,nj->imj", U, lhs, U)
        assert np.array_equal(expected, actual)
    ans = []
    for U in (omega, rival):
        assert np.array_equal(P @ U, U @ P)
        assert np.array_equal(U @ U, I)
        U3 = np.kron(rotation(3), U)
        normal = 2 * np.eye(24) - U3 - U3.T
        assert np.array_equal(np.linalg.matrix_power(U3, 3), np.kron(np.eye(3), U))
        energy = np.rint(np.linalg.eigvalsh(normal)).astype(int)
        assert np.array_equal(energy, np.repeat([0, 1, 3, 4], [4, 8, 8, 4]))
        basis = np.where(np.diag(P @ U) == 1)[0].tolist()
        assert all(
            set(np.flatnonzero(lhs[a, :, b])) <= set(basis)
            for a, b in product(basis, repeat=2)
        )
        e2 = np.tile(np.eye(8, dtype=int)[2], 3)
        f = 0 if 2 in basis else 4
        assert np.array_equal(normal @ e2, f * e2)
        ans.append(
            {
                "diagonal": np.diag(U).tolist(),
                "parallel_basis": basis,
                "orbit_levels": energy.tolist(),
                "marked_energy": f,
            }
        )
    # The split preserves a subalgebra, but the projector is not multiplicative.
    assert np.array_equal(P @ lhs[4, :, 4], -I[0]) and not (P @ I[4]).any()
    return ans


def schedules():
    lhs = table()
    P = np.diag([1] * 4 + [0] * 4)
    data = {}
    for w in (1, 2):
        terms = []
        for theta in range(12):
            assert records(theta, w) == records(0, w)
            legal = set()
            for j in range(4):
                if all(
                    np.array_equal(P @ lhs[i], lhs[i] @ P)
                    for x in (j, j + 4, j + 8)
                    for t in (0, theta)
                    for date in range(3)
                    for i in range(4, 8)
                    if active(t, w, x + 4 * (date + (i - 4) // 2))
                ):
                    legal.add(j)
            assert legal == slots(theta, w) == slots(theta % 4, w)
            terms.append(sorted(legal))
        data[w] = {"single": records(0, w), "common": terms}
    return data


def endpoint(d, m, r):
    """Transition on m*d regular cells and r internal sheets."""
    n = d * m
    pi = np.kron(rotation(n), np.eye(r))
    transport = np.linalg.matrix_power(pi, m)
    G = np.eye(n * r)
    if n % 2 == 0:
        if d % 2 == 1:
            block = -np.eye(r)
        elif r == 2:
            c, s = np.cos(np.pi / d), np.sin(np.pi / d)
            block = np.array([[c, -s], [s, c]])
        else:
            return None
        for k in range(0, n * r, m * r):
            G[k : k + r, k : k + r] = block
    W = pi @ G
    assert np.max(np.abs(W @ transport - transport @ W)) < 1e-12
    assert (
        np.max(
            np.abs(
                np.linalg.matrix_power(W, n) - (-1 if n % 2 == 0 else 1) * np.eye(n * r)
            )
        )
        < 1e-12
    )
    return W


def real_path(W, t):
    """Spectral polynomial on a signed permutation with no -1 eigenvalue."""
    n = W.shape[0]
    N = next(
        k
        for k in range(1, 2 * n + 1)
        if np.max(np.abs(np.linalg.matrix_power(W, k) - np.eye(n))) < 1e-10
    )
    Z = np.zeros_like(W, dtype=complex)
    cols = np.arange(N)
    for k in range(N):
        angle = 2 * np.pi * (k if k < N / 2 else k - N) / N
        Z += (
            np.exp(1j * angle * t)
            * sum(
                c * np.linalg.matrix_power(W, j)
                for j, c in enumerate(np.exp(-1j * angle * cols))
            )
            / N
        )
    assert np.max(np.abs(Z.imag)) < 1e-10
    return Z.real


def strip(d, m, r):
    n = d * m
    W = endpoint(d, m, r)
    pi = np.kron(rotation(n), np.eye(r))
    if W is None:
        # Enumerate all permitted endpoint signs for one sheet.
        signs = [
            round(np.linalg.det(rotation(n) @ np.diag(list(s) * d)))
            for s in product((1, -1), repeat=m)
        ]
        assert set(signs) == {-1}
        return {"negative_endpoints": len(signs)}
    nt = n * r
    I = np.eye(nt)
    T = np.linalg.matrix_power(pi, m)
    old = np.array([np.kron(np.diag(np.eye(n)[j]), np.eye(r)) for j in range(n)])

    def check(err):
        assert np.max(np.abs(err)) < 1e-10

    for t in (0, 0.25, 0.5, 0.75, 1):
        H = real_path(W, t)
        check(H.T @ H - I)
        check(H @ T - T @ H)
        now = H @ old @ H.T
        check(now.sum(axis=0) - I)
        check(
            np.einsum("iab,jbc->ijac", now, now)
            - np.eye(n)[:, :, None, None] * now[:, None]
        )
        check(T @ now @ T.T - np.roll(now, m, axis=0))
        if t == 0:
            check(now - old)
        if t == 1:
            check(now - pi @ old @ pi.T)
        if (d, m, r) == (3, 4, 1):
            # One literal 96-dimensional split, two differently placed controls.
            p = sum(now[k] for k in (3, 7, 11))
            check(p @ p - p)
            check(T @ p - p @ T)
            check(np.trace(p) - 3)
            for theta in (0, 1):
                for date in range(3):
                    a = sum(now[(theta + i - 4 * date) % 12] for i in (0, 1))
                    check(a @ p)
            U = np.kron(T, np.diag([1, 1, -1, -1, 1, 1, -1, -1]))
            Hproj = np.kron(p, np.diag([1] * 4 + [0] * 4))
            check(U @ Hproj @ U.T - Hproj)
            check(Hproj @ Hproj - Hproj)
    return {"size": nt, "all_cell_products": n * n, "samples": 5, "tolerance": "1e-10"}


def run():
    return {
        "cells": schedules(),
        "attachments": fibres(),
        "real_paths": {
            f"{d},{m},{r}": strip(d, m, r)
            for d, m, r in [(3, 4, 1), (3, 3, 1), (4, 3, 1), (4, 3, 2)]
        },
    }


if __name__ == "__main__":
    output(run)
