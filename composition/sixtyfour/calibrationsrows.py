"""LXIV. Price of the union of original delivery rights versus new standby labels."""

from itertools import combinations as choose

from ..fiftyseven.calibrations_spares import TABLE, ann
from ..sixty.calibrationskits import O, P, U, extend, names
from ..sixtyone.calibrations import old
from ..sixtyone.calibrationsrights import mask
from ._write import emit

DAMAGE = (*choose(O, 3), (5, 7, 9))


def certificates(A):
    U0 = mask(i for i, f in enumerate(P) if f <= 3613 and i not in A)
    masks = []
    for d in DAMAGE:
        pool = tuple(A[i] for i in U if i not in d)
        out = []
        for system in TABLE["systems"]:
            v = next(t for Y in choose(pool, 7) if (t := ann([system[i] for i in Y])))

            def dot(i, v=v, system=system):
                return sum(a * b for a, b in zip(v, system[i], strict=True))

            if any(dot(i) for i in pool):
                out.append(U0)
                continue
            out.append(mask(i for i in names(U0) if dot(i)))
        supported = 0
        for Y in choose(pool, 7):
            supported |= extend(Y) & U0
        assert supported and not supported & ~(out[0] & out[1])
        masks.append((d, *out, supported))
    return masks


def least(vectors, h=2):
    possible = {0}
    for V in sorted(set(vectors), key=int.bit_count):
        new = set()
        for S in possible:
            n = h - (V & S).bit_count()
            if n <= 0:
                new.add(S)
            elif n + S.bit_count() <= 8:
                new.update(S | mask(Y) for Y in choose(names(V & ~S), n))
        possible = new
    order = min(possible, key=lambda x: (x.bit_count(), x))
    return [names(order), sum(t.bit_count() == order.bit_count() for t in possible)]


def run():
    data = []
    for i, b in enumerate(old(59, "cohort")["spares"]):
        A = b["start"]
        C = certificates(A)
        menu = [b["kit"], old(61, "calibrationsrights")[i][0]["matched"][0][1][0]]
        rights = []
        for K in menu:
            bad = [
                (d, r & ~mask(K)) for d, _, r, _ in C if (r & mask(K)).bit_count() == 1
            ]
            assert all((r & mask(K)).bit_count() >= 1 for _, _, r, _ in C)
            unique = {r: d for d, r in bad}
            disjoint = next(
                V
                for V in choose(unique, 3)
                if sum(r.bit_count() for r in V) == sum(V).bit_count()
            )
            rights.append([K, [[unique[r], names(r)] for r in disjoint]])
        bids = [
            least(v)
            for v in (
                [r for _, _, r, _ in C],
                [x for _, p, r, _ in C for x in (p, r)],
                [z for *_, z in C],
            )
        ]
        seats = bids[2][0]
        recipes = []
        for d, _, _, V in C:
            a, b = names(V & mask(seats))[:2]
            pool = tuple(A[j] for j in U if j not in d)
            menus = [
                next(
                    x for x in pool if extend(tuple(y for y in pool if y != x)) >> s & 1
                )
                for s in (a, b)
            ]
            recipes.append([d, a, b, menus])
        print(i, bids, flush=True)
        data.append([A, rights, bids, recipes])
    return data


if __name__ == "__main__":
    emit(run)
