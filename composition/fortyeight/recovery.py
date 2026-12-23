"""One adaptive local probe. Minimize actual (first answer, local word) conflicts."""

from functools import cache
from itertools import combinations, product

from ..thirtythree.recovery import earlier, old, r


@cache
def compatibility(small):
    panel = earlier("recovery")

    def ok(m, d):
        return all(
            not m & u
            or r.bill(m & u, d)[0][0] <= panel["panels"][d]["cases"][u - 1]["target"]
            for u in (small, small + 32)
        )

    table = [[ok(m, d) for m in range(64)] for d in range(2)]
    assert all(v[x & y] for v in table for x in range(64) if v[x] for y in range(64))
    return table


@cache
def pool(z, a, x, h):
    # A state is clean or has already consumed its single error, which
    # can be a flip or an erasure. Value 2 denotes a flagged bit.
    return tuple(
        tuple(
            (t, loss)
            for t in range(6)
            if z >> t & 1
            if (loss := int(a >> t & 1 != x) + int(h >> t & 1 != w)) <= 1
        )
        for w in range(3)
    )


def analyze(small, d):
    valid = compatibility(small)

    @cache
    def support(word, probe, clean):
        out = [0, 0, 0]
        for t, loss in word:
            if clean and loss:
                continue
            out[probe >> t & 1] |= 1 << t
            if not clean and not loss:
                for y in range(3):
                    out[y] |= 1 << t
        if not all(valid[1 - d][v] for v in out):
            return None
        return out

    @cache
    def one(words, probes, clean):
        for p in probes:
            merged = [0, 0, 0]
            for w in words:
                masks = support(w, p, clean)
                if masks is None:
                    break
                for y, m in enumerate(masks):
                    merged[y] |= m
            else:
                if all(valid[d][v] for v in merged):
                    return True
        return False

    @cache
    def two(words, probes, clean):
        # Identical probes are allowed. A two-symbol code partitions at
        # most three words into a singleton and its complement.
        return not words or any(
            one((w,), probes, clean) and one(words[:j] + words[j + 1 :], probes, clean)
            for j, w in enumerate(words)
        )

    @cache
    def legal(words, pair, wide):
        # A flagged return consumes the fault and requires a clean
        # replacement, either a fixed bit or one of two installed probes.
        if not one(words, (0,), True) and not two(words, pair, True):
            return False
        if wide:
            return all(one((w,), r.BITS, False) for w in words)
        return two(words, r.BITS, False)

    @cache
    def feasible(pair, wide, x, subset):
        good = {}
        for a in range(1, 32):
            for h in range(1, 32):
                data = pool(small + 32, a, x, h)
                words = tuple(w for j, w in enumerate(data) if w and subset >> j & 1)
                if legal(words, pair, wide):
                    good[a] = h
                    break
        return good

    def audit(pair, priv):
        menus = [[feasible(pair, priv == x, x, m) for m in range(8)] for x in range(3)]
        losses = [
            [a, [x for x in range(3) if a not in menus[x][7]]] for a in range(1, 32)
        ]
        assert all(lost for _, lost in losses)
        assert not set(menus[0][7]).intersection(menus[1][7])
        assert menus[0][7] and menus[1][7] and len(menus[2][7]) == 31

        def witness(group):
            choices = [menus[x][m] for x, m in enumerate(group)]
            for a in choices[0]:
                if all(a in g for g in choices):
                    return [a, *[g[a] for g in choices]]

        for group in sorted(
            product(range(8), repeat=3), key=lambda p: sum(v.bit_count() for v in p)
        ):
            if witness(group):
                continue
            deletions = []
            for x, m in enumerate(group):
                for w in range(3):
                    if m >> w & 1:
                        smaller = list(group)
                        smaller[x] ^= 1 << w
                        win = witness(smaller)
                        assert win
                        deletions.append([x, w, win])
            return [1, losses, [0, 1]], [small, d, priv, pair, group, deletions]
        raise AssertionError

    return audit


def run(times, inputs):
    # The inherited depth is one on all four nested pairs.
    checks = {z: sim[0] for z, _, sim in old("sites")}
    cases = []
    audits = {}
    for small in (26, 27, 30, 31):
        assert checks[small + 32] == 0
        for d in (0, 1):
            valid = compatibility(small)[d]
            assert valid[2] and valid[16] and not valid[18]
            assert all((a >> 1 & 1) != (a >> 4 & 1) for a in (3, 21))
            cases.append([small, d, 1, 4, 3, 21])
            audits[small, d] = analyze(small, d)
    rows = []
    proofs = []
    for priv in range(3):
        for pair in combinations(r.BITS, 2):
            sets = []
            for small in (26, 27, 30, 31):
                log = []
                for d in (0, 1):
                    loss, core = audits[small, d](pair, priv)
                    log.append(loss)
                    proofs.append(core)
                sets.append([small, small + 32, log])
            rows.append([priv, pair, sets])
    return {"cases": cases, "rows": rows, "cores": proofs}
