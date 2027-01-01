"""Non-Hamilton projections of a shortest outer position, tested at an issued prefix."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import link_paths

from .issued_last import fixed, inspect, lift, longer, signature, terms, xors


def additional(adj):
    vertices = set(range(1, 15))
    A = [sorted(adj[i] & vertices) for i in range(15)]
    for i in vertices:
        for j in A[i]:
            r, s = adj[i] & adj[j] - set(range(15))
            assert not (adj[r] & adj[s] - set(range(15)))

    def search(P):
        if len(P) == 14:
            if P[0] not in A[P[-1]] or P[1] == P[-1] or P[-2] == P[0]:
                return
            D = vertices - set(P)
            if len(D) > 2 or (len(D) == 2 and max(D) not in A[min(D)]):
                return
            if len(D) == 0:
                return
            if all(
                P <= L[j:] + L[:j]
                for L in (P, P[::-1])
                for j in range(14)
                if L[j] == P[0]
            ):
                yield P
            return
        for t in A[P[-1]]:
            if t >= P[0] and (len(P) <= 1 or P[-2] != t):
                yield from search(P + [t])

    return [P for v in range(1, 15) for P in search([v])]


def run(activated=None):
    _, _, _, _, adj, D, _, _, z = terms()
    H = inspect(adj, D, z)[0]
    W = longer()
    W = W + ([activated] if activated else [])
    R = [signature(t, D) for t in W]
    V = list(range(1, 15))
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    weights = {}
    for i in V:
        opts = {labels[i][signature(y, D) & z[i]] for y in link_paths(adj, i)}
        table = {0: 0}
        for d in range(1, 9):
            for x in tuple(table):
                for v in opts:
                    table.setdefault(x ^ v, d)
        assert len(table) == 256
        weights[i] = table
    prev = {i: tuple(labels[i][y & z[i]] for y in R[8:]) for i in V}
    base = {i: 255 ^ xors(prev[i]) for i in V}
    local = {}
    for h in H:
        for k, y in enumerate(fixed(adj, D, z, h)):
            name = signature(y, D)
            m = [(k % 2) ^ ((k // 2) * (j % 2)) for j in range(14)]
            for j, i in enumerate(h):
                a, b = h[j - 1], h[(j + 1) % 14]
                code = labels[i][name & z[i]]
                assert local.setdefault((i, a, b, m[j - 1], m[j]), code) == code
                assert local.setdefault((i, b, a, m[j], m[j - 1]), code) == code
    assert len(local) == 14 * 6 * 4
    n = 1 << 14
    A = (1 << n) - 1
    bits = [
        (A // ((1 << (2 << j)) - 1)) * (((1 << (1 << j)) - 1) << (1 << j))
        for j in range(14)
    ]
    pairs = {}
    for i, j in combinations(V, 2):
        if i not in adj[j]:
            row = {0}
            for a, b in zip(prev[i], prev[j], strict=True):
                row |= {t ^ a ^ b for t in row}
            assert len(row) == 1 << (len(W) - 8)
            pairs[i, j] = row
    paths = additional(adj) + (H if activated else [])
    report = []
    for h in paths:
        possible = {i: {0: A} for i in V}
        for j, i in enumerate(h):
            q = {}
            for a in (0, 1):
                for b in (0, 1):
                    c = local[i, h[j - 1], h[(j + 1) % 14], a, b]
                    hit = (bits[j - 1] if a else A ^ bits[j - 1]) & (
                        bits[j] if b else A ^ bits[j]
                    )
                    for r, m in possible[i].items():
                        q[c ^ r] = q.get(c ^ r, 0) | (hit & m)
            possible[i] = q
        need = {}
        for i in V:
            need[i] = xors(
                u for k, u in possible[i].items() if weights[i][base[i] ^ k] >= 3
            )
        large = (
            {
                i: xors(
                    u for k, u in possible[i].items() if weights[i][base[i] ^ k] >= 2
                )
                for i in V
            }
            if activated
            else {}
        )
        ok = A
        good = A
        for i, j in sorted(
            pairs, key=lambda p: len(possible[p[0]]) * len(possible[p[1]])
        ):
            conflict = 0
            for key, part in possible[i].items():
                for k, y0 in possible[j].items():
                    if key ^ k in pairs[i, j]:
                        conflict |= part & y0
            ok &= A ^ conflict
            good &= A ^ (need[i] & need[j])
            if activated:
                good &= A ^ ((large[i] & need[j]) | (large[j] & need[i]))
            if not ok:
                break
        verify = ok & good
        survivors = []
        while verify:
            t = verify & -verify
            verify ^= t
            survivors.append(t.bit_length() - 1)
        if ok:
            # Literal check of the tetrahedral formula at one accepted port word.
            m = (ok & -ok).bit_length() - 1
            r = signature(lift(adj, h, m), D)
            assert all((possible[i][labels[i][r & z[i]]] >> m) & 1 for i in V)
            report.append([h, ok.bit_count(), survivors])
    return {"visits": len(paths), "nonempty": report}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
