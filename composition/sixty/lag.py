"""One damaged binary hint before buying a mixed packet or choosing a shelf."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations as choose
from itertools import combinations_with_replacement, product
from math import prod
from pathlib import Path

ARCHIVE = Path(__file__).parents[2] / "artifacts"
LENGTHS = (0, 2, 4, 6)
PACKETS = list(choose(LENGTHS, 2))


def orbit(w):
    return min(
        (v >> k | v << (14 - k)) & 16383 for k in range(14) for v in (w, w ^ 16383)
    )


def starts():
    old = json.loads((ARCHIVE / "campaign59/spiralfield.json").read_text())
    bank = old["stocks"]["supply"]["10752/1/7"][3]
    assert len({(r, i) for r, i, _ in bank}) == 1894
    src = defaultdict(list)
    for r, i, w in bank:
        step = 4 * r // 7
        word = 0
        for j in range(14):
            z = (2 * r - 1) ** 2 + i + j * step
            for _ in range((step & -step).bit_length() + 6):
                z = (3 * z + 1) // 2 if z % 2 else z // 2
            word |= (z & 1) << j
        assert w == word
        src[orbit(w)].append([r, i])
    return src


def panels(w):
    signs = [1 - 2 * (w >> j & 1) for j in range(14)]
    values = {a: [prod((2 * signs)[i : i + a]) for i in range(14)] for a in LENGTHS}

    def mixed(a, b):
        return tuple(
            sum(v * values[b][(i + lag) % 14] for i, v in enumerate(values[a]))
            for lag in range(14)
        )

    diagonal = prod(signs), *(mixed(a, a) for a in LENGTHS)
    return diagonal, tuple(mixed(*p) for p in PACKETS)


def collide(x, y):
    """Explicit swaps on the full report including positions agreeing at first."""
    diff = [i for i, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]
    if len(diff) <= 1:
        return [0, 0, 0, 0, diff[0] if diff else 0]
    if len(diff) > 5 or sum((Counter(x) - Counter(y)).values()) > 1:
        return None

    def edits(a):
        u = bytearray(v + 14 for v in a)
        yield bytes(u), (0, 0)
        for i, j in choose(range(len(a)), 2):
            if u[i] == u[j]:
                continue
            u[i], u[j] = u[j], u[i]
            raw = bytes(u)
            u[i], u[j] = u[j], u[i]
            yield raw, (i, j)

    # A single omission must leave one of the halves intact. Compare
    # all distinct swapped records, using an intact half as a lookup key.
    mid = len(x) // 2
    index = defaultdict(list)
    for raw, swap in edits(x):
        value = int.from_bytes(raw, "little")
        index[0, raw[:mid]].append((value, swap))
        index[1, raw[mid:]].append((value, swap))
    for raw, swap in edits(y):
        value = int.from_bytes(raw, "little")
        for key in ((0, raw[:mid]), (1, raw[mid:])):
            for other, left in index.get(key, ()):
                diff_bits = other ^ value
                k = max(0, (diff_bits.bit_length() - 1) // 8)
                if not diff_bits & ((1 << (8 * k)) - 1):
                    return [*left, *swap, k]
    return None


def late_groups(offers):
    # All clients in this tier have the same purchase count.
    union = sorted(set.union(*offers))
    full = set(range(len(offers)))
    for n in range(1, len(union) + 1):
        chosen = next(
            (
                list(T)
                for T in choose(union, n)
                if all(a.intersection(T) for a in offers)
            ),
            None,
        )
        if chosen is not None:
            break
    clique = []
    for r in range(n, 0, -1):
        clique = next(
            (
                list(T)
                for T in choose(sorted(full), r)
                if all(not offers[i] & offers[j] for i, j in choose(T, 2))
            ),
            [],
        )
        if clique:
            break
    return chosen, clique


def mixed_lags():
    src = starts()
    groups = defaultdict(list)
    options = {}
    for w in sorted(src):
        diag, options[w] = panels(w)
        groups[diag].append(w)
    assert len(src) == 94 and len(groups) == 60
    rejects = [[] for _ in PACKETS]
    clients = []
    late = defaultdict(list)
    for group in groups.values():
        idx = len(clients)
        before = []
        blocked = []
        if len(group) == 1:
            offers = {()}
        else:
            a, b = group
            for j in range(6):
                count = sum(
                    x != y for x, y in zip(options[a][j], options[b][j], strict=True)
                )
                if count < 2:
                    rejects[j].append(idx)
                before.append(count)
            # Packets from modules 0,* are physically allowed too.
            for size in (1, 2, 3):
                offers = set()
                for menu in combinations_with_replacement(range(6), size):
                    x = sum((options[a][j] for j in menu), ())
                    y = sum((options[b][j] for j in menu), ())
                    miss = collide(x, y)
                    if miss is None:
                        offers.add(menu)
                    else:
                        blocked.append([menu, miss])
                if offers:
                    break
        assert offers
        late[len(min(offers))].append((idx, offers))
        clients.append(
            {
                "orbits": group,
                "starts": [src[w][0] for w in group],
                "weight": sum(len(src[w]) for w in group),
                "timely_distance": before,
                "late_minima": sorted(offers),
                "late_collisions": blocked,
            }
        )
    prices = []
    for n, rows in sorted(late.items()):
        menu, witnesses = late_groups([s for _, s in rows])
        prices.append(
            [
                n,
                len(rows),
                sum(clients[i]["weight"] for i, _ in rows),
                menu,
                [rows[i][0] for i in witnesses],
            ]
        )
    assert [len(r) for r in rejects] == [34, 34, 34, 2, 1, 3]
    assert not any(set(x) & set(y) for x, y in choose(rejects[3:], 2))
    return {
        "packets": PACKETS,
        "blocked_at_one": rejects,
        "minimal_triples": list(product(*rejects[3:])),
        "late": prices,
        "classes": clients,
    }


def crossed():
    return [
        s
        for s in choose(range(9), 3)
        if len({i // 3 for i in s}) == 3 or len({i % 3 for i in s}) == 3
    ]


def triangle_test():
    # A hypothetical triangle-free graph must hit every transverse triple.
    edges = list(choose(range(9), 2))

    def mask(s):
        return sum(1 << edges.index(e) for e in choose(s, 2))

    triples = [mask(s) for s in choose(range(9), 3)]
    demands = [mask(s) for s in crossed()]
    visits = 0

    def branch(fixed, forbidden):
        nonlocal visits
        visits += 1
        for t in triples:
            hit = t & fixed
            if hit == t:
                return True
            if hit.bit_count() == 2:
                forbidden |= t ^ hit
        choices = min(
            (v & ~forbidden for v in demands if not v & fixed),
            key=int.bit_count,
            default=-1,
        )
        if choices < 0:
            return False
        while choices:
            edge = choices & -choices
            if not branch(fixed | edge, forbidden):
                return False
            forbidden |= edge
            choices ^= edge
        return True

    assert branch(0, 0)
    return [len(triples), len(demands), visits]


def intact_columns():
    # Complement each column to put zero in the last position.
    signatures = [
        sum(
            1 << idx
            for idx, s in enumerate(crossed())
            if len({word >> i & 1 for i in s}) == 1
        )
        for word in range(256)
    ]
    assert all(signatures)
    profile = [0] * 7
    winner = []

    def walk(columns, candidates):
        nonlocal winner
        profile[len(columns)] += 1
        if len(columns) > len(winner):
            winner = columns
        for j, a in enumerate(candidates):
            walk(
                [*columns, a],
                [b for b in candidates[j + 1 :] if not signatures[a] & signatures[b]],
            )

    walk([], list(range(256)))
    return {"size_counts": profile, "five": winner}


def joint():
    # Append any number of copies of the 3-bit columns.
    A = [0, 0, 7, 1, 8, 11, 6, 13, 14]
    B = [0, 0, 3, 0, 5, 6, 3, 5, 5]
    checks = []
    for i, j, k in crossed():
        pair = next(
            (
                [a, b]
                for a, b in choose([i, j, k], 2)
                if (A[a] ^ A[b]).bit_count() >= 3 and (B[a] ^ B[b]).bit_count() >= 2
            ),
            None,
        )
        if pair is None:
            assert ((A[i] ^ A[j]) | (A[i] ^ A[k])).bit_count() >= 3
            assert ((B[i] ^ B[j]) | (B[i] ^ B[k])) == 7
        checks.append([[i, j, k], pair])
    return {
        "base": A,
        "repeat": B,
        "transversal": checks,
        "triangle": triangle_test(),
        "two_intact": intact_columns(),
    }


def walk_laws():
    from mpmath.ctx_iv import MPIntervalContext

    from .walkcellstriple import physical, triangle

    iv = MPIntervalContext()
    iv.dps = 60
    return {
        "prefixes": sum(map(len, physical()["parents"].values())),
        "bounds": triangle(iv),
    }


def run():
    return {"physical": mixed_lags(), "joint": joint(), "terminal": walk_laws()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
