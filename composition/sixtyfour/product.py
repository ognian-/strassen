"""The degree-nineteen rational detector and its single damaged coordinate."""

from itertools import permutations, product

from ..sixtythree.product import (
    BINARY,
    MARKED,
    SEXTICS,
    WORDS,
    U,
    V,
    match,
    partners,
    parts,
    read,
    reorder,
    second,
)
from ._write import emit


def residue_test():
    """Use a fixed orbit only. Identical grade forces identical ordinary residues."""
    receipt = []
    for degree in (5, 4, 3):
        slots = list(parts(degree))
        pos = {x: i for i, x in enumerate(slots)}
        linked = []
        for i, x in enumerate(slots):
            line = []
            for v in V.values():
                z = tuple(3 * a + b for a, b in zip(x, v, strict=True))
                if max(z) > 32:
                    continue
                q = sum(1 << pos[u] for u, w in partners(z) if u != x)
                line.append((q, tuple((j, 32 - b) for j, b in enumerate(z) if b >= 31)))
            linked.append(sorted(line, key=lambda g: g[0].bit_count()))
        results = []
        for r in product(range(3), repeat=6):
            if (
                sum(r) != 19 - 3 * degree
                or min(r[k:5] + r[:k] + r[5:] for k in range(5)) != r
            ):
                continue
            mask = (1 << len(slots)) - 1
            rounds = 0
            while mask:
                old = mask
                for i, edges in enumerate(linked):
                    if (mask >> i) & 1 and any(
                        not (q & mask) and all(r[j] <= c for j, c in guards)
                        for q, guards in edges
                    ):
                        mask ^= 1 << i
                rounds += 1
                assert mask != old
            results.append([r, rounds])
        receipt.append([degree, len(slots), results])
    return receipt


def orbit_rules():
    """First five slots rotate. Store damage at 0 or 5 in these coordinates."""
    idx = {x: i for i, x in enumerate(SEXTICS)}
    maps = {}
    lines = [[], []]
    for x in SEXTICS:
        pair = [[], []]
        for v in V.values():
            z = tuple(3 * s + t for s, t in zip(x, v, strict=True))
            if max(z) > 32:
                continue
            choices = [(u, match(w)) for u, w in partners(z) if u != x]
            for a, j in enumerate((0, 5)):
                if z[j] == 32:
                    continue
                row = []
                for u, p in choices:
                    h = p.index(j)
                    q = p[h:5] + p[:h] + p[5:] if h != 5 else p
                    if q not in maps:
                        maps[q] = [
                            sum(((m >> i) & 1) << r for r, i in enumerate(q))
                            for m in range(64)
                        ]
                    row.append(
                        (
                            idx[u],
                            int(h == 5),
                            maps[q],
                            idx[reorder(u, q)],
                            idx[reorder(x, q)],
                        )
                    )
                pair[a].append(row)
        for out, seq in zip(lines, pair, strict=True):
            out.append(sorted(seq, key=len))
    return lines


def aligned():
    rules = orbit_rules()
    zero = [[set() for _ in range(64)] for j in range(2)]
    for m in range(32, 64):
        for j in range(2):
            zero[j][m] = {
                i
                for i, x in enumerate(SEXTICS)
                if all(t != 5 or not (m & (1 << k)) for k, t in enumerate(x))
            }
    log = []
    while True:
        counts = [
            sum(
                len(sets[m])
                for sets in zero
                for m in range(32, 64)
                if m.bit_count() == k
            )
            for k in range(1, 7)
        ]
        log.append(counts)
        if not sum(counts):
            return log
        nxt = [[set() for _ in range(64)] for j in range(2)]
        for j in range(2):
            for m in range(32, 64):
                s = zero[j][m]
                for i in s:
                    if all(
                        any(
                            u in s and r in zero[h][p[m]] and t in zero[h][p[m]]
                            for u, h, p, r, t in row
                        )
                        for row in rules[j][i]
                    ):
                        nxt[j][m].add(i)
        assert nxt != zero
        zero = nxt


def spread():
    """Follow binary implications from an aligned 51. A single orbit-compatible exception."""
    slot = {x: i for i, x in enumerate(SEXTICS)}
    orbit = {w: min(tuple((t * j) % 33 for j in w) for t in U) for w in WORDS}
    rows = [{} for _ in range(6)]
    for z in BINARY:
        a, b = read(z)
        for p in permutations(range(6)):
            i, j = [(slot[reorder(x, p)], orbit[reorder(w, p)]) for x, w in (a, b)]
            for k, r in enumerate(rows):
                if sum(z) == 35 and z[p[k]] == 10:
                    continue
                r.setdefault(i, set()).add(j)
                r.setdefault(j, set()).add(i)
    forces = []
    seed = slot[(0, 0, 0, 0, 1, 5)]
    for j, r in enumerate(rows):
        f, v = {seed}, {orbit[MARKED]}
        while True:
            add = {p for i in f for k in v for p in r.get((i, k), ())}
            a, b = f | {i for i, _ in add}, v | {k for _, k in add}
            if a == f and b == v:
                break
            f, v = a, b
        if not j:
            x = (0, 0, 0, 0, 5, 1)
            assert slot[x] in f and V[23] == (8, 29, 2, 32, 17, 11)
            z = tuple(3 * i + w for i, w in zip(x, V[23], strict=True))
            alternatives = []
            for u, w in partners(z):
                if u == x:
                    continue
                p = match(w)
                new = (p.index(0) - p.index(4) - 1) % 5
                assert new != 0 and p[5] == 5
                alternatives.append([u, w, new])
            assert len(alternatives) == 3
        else:
            assert len(v) == 144 and sum(5 in SEXTICS[i] for i in f) == 30
        forces.append([j, len(f), len(v), sum(5 in SEXTICS[i] for i in f)])
    return {"binary": forces, "last_row": z, "good_seeds": alternatives}


def run():
    return {
        "residues": residue_test(),
        "aligned": aligned(),
        "spread": spread(),
        "second": second(),
    }


if __name__ == "__main__":
    emit(run)
