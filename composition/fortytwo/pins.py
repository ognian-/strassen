"""Recover named palette optima and find separating internal clades."""

from .common import get, past
from ..thirtythree.stems import A, read, regions, named
from functools import cache


def run(times, inputs):
    panel = past(39, "sites")["palette"]
    schedule = get("readers", inputs)["plan"]
    rows = get("sites", inputs)["palette"]
    top = get("joins", inputs)[0][-1][0][2][1]
    folder = A / "palette"
    local = regions(folder, 125)
    charts = {i for g in local.values() for i, j in g}
    rules = {}
    for r in read(folder / "regional-rules.tsv"):
        i = int(r["chart"])
        if i not in charts:
            continue
        s = r["splits"].split(",")[0]
        rules[i, int(r["node"])] = (
            int(r["mask"], 16) if s == "-" else tuple(map(int, s.split("/")))
        )

    def verify(children, fixed, states, f, cut, ban, must, keys):
        from a15_stem_witness import hierarchy, bits

        parts = hierarchy(
            max(f.leaves).bit_length(),
            sorted(must | {(1 << max(f.leaves).bit_length()) - 1}),
        )
        assert parts[cut] == children

        def read_state(x):
            return tuple(
                int(f"{x:0{f.ones.bit_length() // 4 + 1}x}"[i - 1], 16)
                for i in panel["sites"]
            )

        def join(a, b):
            return tuple((x & y) or (x | y) for x, y in zip(a, b, strict=True))

        def merge(A, B, mask, store):
            for x, X in A.items():
                for y, Y in B.items():
                    store.setdefault(join(x, y), X | Y | {mask})

        compressed = {}

        @cache
        def build(mask):
            if mask in compressed:
                return compressed[mask]
            if mask.bit_count() == 1:
                return {read_state(f.leaves[mask]): set()}
            if mask in local:
                t = list(bits(mask))
                result = {}
                for i, j in local[mask]:

                    def walk(k):
                        move = rules[i, k]
                        if isinstance(move, int):
                            x = t[move.bit_length() - 1]
                            return x, read_state(f.leaves[x]), set()
                        (x, a, g), (y, b, h) = map(walk, move)
                        assert not x & y
                        return x | y, join(a, b), g | h | {x | y}

                    m, v, z = walk(j)
                    assert m == mask
                    result.setdefault(v, z)
                return result

            @cache
            def combine(group):
                if len(group) == 1:
                    return build(group[0])
                m = sum(group)
                rec = {}
                if m not in ban:
                    for b in range(1, (1 << len(group)) - 1, 2):
                        U, V = [
                            tuple(v for j, v in enumerate(group) if (b >> j & 1) == k)
                            for k in (0, 1)
                        ]
                        merge(combine(U), combine(V), m, rec)
                return rec

            group = parts[mask]
            if len(group) > 12:
                # A constructive subfamily suffices. Coalesce only identical
                # singleton profiles and keep actual named clades throughout.
                from collections import Counter

                pattern, count = Counter(
                    tuple(sorted(build(v))) for v in group
                ).most_common(1)[0]
                assert count == 20 and len(pattern) == 1
                same = [v for v in group if tuple(sorted(build(v))) == pattern]
                group = [v for v in group if v not in same]
                aggregate = combine((same[0],))
                used = same.pop(0)
                while same:
                    v = next(x for x in same if used | x not in ban)
                    new = {}
                    merge(aggregate, build(v), used | v, new)
                    aggregate = new
                    used |= v
                    same.remove(v)
                compressed[used] = aggregate
                group = group + [used]
            return combine(tuple(group))

        tables = [build(v) for v in children]
        assert [sorted(d) for d in tables] == [
            list(map(tuple, g)) for g in panel["states"]
        ]
        order = sorted(
            range(len(children)),
            key=lambda j: (
                next(i for i, (x, *_) in enumerate(schedule) if x & children[j]),
                j,
            ),
        )
        probes = [z for x, _, ys in schedule for z in [x, *ys]]
        assert all((v & x) in (0, v) for x in probes for v in children)
        out = []
        targets = sorted(
            {
                tuple(choice)
                for _, _, _, _, cells in rows
                for forms, assign, h, vertices in cells
                for choice in assign
            }
        )
        for choice in targets:
            tree = set(top)

            for j in order:
                d = tables[j]
                v = sorted(d)[choice[j]]
                tree.update(d[v])

            assert must <= tree and not ban & tree and len(tree) == 94
            # Reconstruct the complete labelled Fitch vector from this tree.
            full = (1 << max(f.leaves).bit_length()) - 1
            tmp = f.leaves.copy()
            for h, ch in hierarchy(full.bit_length(), sorted(tree | {full})).items():
                if h != full:
                    a, b = ch
                    tmp[h] = f.join(tmp[a], tmp[b])[0]
            assert all(
                read_state(tmp[h]) == sorted(tables[j])[choice[j]]
                for j, h in enumerate(children)
            )

            out.append([choice, sorted(tree), [int(x in tree) for x in probes]])
        from itertools import combinations

        assert len({tuple(t[-1]) for t in out}) == 1
        slots = sorted(
            set.union(*(set(t[1]) for t in out))
            - set.intersection(*(set(t[1]) for t in out))
        )
        candidates = {}
        for x in slots:
            v = tuple(int(x in H) for _, H, _ in out)
            candidates.setdefault(v, x)
        for k in range(len(candidates) + 1):
            win = next(
                (
                    z
                    for z in combinations(candidates, k)
                    if len(set(zip(*z))) == len(out)
                ),
                None,
            )
            if win is not None:
                break
        return dict(
            trees=out,
            price=k,
            questions=[candidates[v] for v in win],
            patterns=len(candidates),
        )

    return named(verify)
