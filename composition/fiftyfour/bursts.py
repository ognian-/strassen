"""Replay all deletion masks and compare full support with adjacent support."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations

from ..fiftythree.receipts import frequencies
from ..liv_pilot.codes import colours, residues
from . import _sender as se


def run(times, inputs):
    hist = Counter()
    examples = {}
    digest = sha256()
    paid = Counter()
    probe_counts = Counter()
    for seq in se.schedules():
        words, rows, G = se.channel(seq)
        raw = {m: f"{v:011b}" for m, v in words.items()}
        adjacent = defaultdict(set)
        bills = defaultdict(Counter)
        origins = defaultdict(Counter)
        for m, w in raw.items():
            for i, j in combinations(range(11), 2):
                v = w[:i] + w[i + 1 : j] + w[j + 1 :]
                if j == i + 1:
                    adjacent[v].add(m)
                origins[v][m] += 1
                bills[v].update(
                    uniform=1, burst=1 + 9 * (i + 1 == j), early=(11 - i) * (11 - j)
                )
        assert rows == origins
        assert {(u, m): dict(b) for u, m, b in frequencies(seq)} == {
            (int(s[::-1], 2), max(r) ^ min(r)): dict(bills[s]) for s, r in rows.items()
        }
        for s, r in sorted(rows.items()):
            fields = [seq, s, sorted(r.items()), sorted(bills[s].items())]
            digest.update(repr(fields).encode())
        for s in (seq, seq[::-1]):
            w, _, graph = se.channel(s)
            for k, ct in residues(w, graph, se.WIDTHS).items():
                for j, q in enumerate(ct):
                    probe_counts[s != seq, k, j] += q == 0
        H = {u: set() for u in words}
        for r in adjacent.values():
            for u in r:
                H[u].update(r - {u})
        c = colours(H, {m: m for m in H})
        e = sum(map(len, H.values())) // 2
        hist[e, c] += 1
        if c == 1:
            examples[seq] = len(adjacent)
        if seq == se.PILOT:
            for d in ("uniform", "burst", "early"):
                denom = sum(b[d] for b in bills.values())
                paid[d] = [
                    denom,
                    sum(bills[s][d] for s, r in rows.items() if len(r) > 1),
                ]
            pilot = [e, c, len(rows), len(adjacent)]
        assert all(H[m] <= G[m] for m in words)
    return {
        "incidence": digest.hexdigest(),
        "rows": 112 * 1100,
        "pilot": pilot,
        "ambiguous": dict(paid),
        "empty": examples,
        "adjacent": [[*q, v] for q, v in sorted(hist.items())],
        "separating": [[*q, v] for q, v in sorted(probe_counts.items())],
    }
