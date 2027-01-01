"""Independent ninth Hamilton lifts beyond eight issued reports."""

import itertools

from .issued_full import fixed, inspect, signature, terms, xors


def tests(kept=(), allmoves=False):
    _F, _K, _top, W, adj, D, _tree, _wires, z = terms()
    H = inspect(adj, D, z)[0]
    signals = [signature(y, D) for y in W]
    labels = [
        {
            xors(y & q for j, y in enumerate(signals) if i >> j & 1): i
            for i in range(256)
        }
        for q in z
    ]
    previous = [
        [None] + [labels[i][signature(y, D) & z[i]] for i in range(1, 15)] for y in kept
    ]
    n = 1 << 14
    A = (1 << n) - 1
    bits = [
        (A // ((1 << (2 << i)) - 1)) * (((1 << (1 << i)) - 1) << (1 << i))
        for i in range(14)
    ]
    survivors = []
    for i, h in enumerate(H):
        options = [signature(y, D) for y in fixed(adj, D, z, h)]
        mask = {}
        for t, k in enumerate(h):
            mask[k] = {}
            for r in range(4):
                code = labels[k][options[r] & z[k]]
                c = A
                for s in ((t - 1) % 14, t):
                    c &= bits[s] if (r % 2) ^ ((r // 2) * (s % 2)) else A ^ bits[s]
                mask[k][code] = c
            assert len(mask[k]) == 4
        ok = A
        common = A
        for u, v in itertools.combinations(h, 2):
            fail = 0
            aliases = {0}
            for p in previous:
                aliases |= {t ^ p[u] ^ p[v] for t in aliases}
            for key, part in mask[u].items():
                for x in aliases:
                    fail |= part & mask[v].get(key ^ x, 0)
            common &= A ^ fail
            if u not in adj[v]:
                ok &= A ^ fail
        if allmoves:
            while ok:
                survivors.append([i, (ok & -ok).bit_length() - 1])
                ok &= ok - 1
            continue
        survivors.append(
            [
                i,
                ok.bit_count(),
                common.bit_count(),
                (ok & -ok).bit_length() - 1,
                (common & -common).bit_length() - 1,
            ]
        )
    return survivors


def lift(adj, h, s):
    P = []
    for i, (u, v) in enumerate(zip(h, h[1:] + h[:1], strict=True)):
        P.append(sorted(x for x in adj[u] & adj[v] if x >= 15)[(s >> i) & 1])
    W = []
    for i, p in enumerate(P):
        (x,) = [w for w in adj[p] & adj[P[i - 1]] if w >= 15]
        W.extend((x, p))
    return W


def longer():
    _F, _K, _top, W, adj, D, _tree, _wires, z = terms()
    H = inspect(adj, D, z)[0]
    return W + [lift(adj, H[i], r) for i, r in [(1, 702), (2, 3873), (6, 12683)]]


def run():
    W = longer()
    return [{"n": n, "choices": tests(W[8 : n - 1])} for n in range(9, 13)]


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
