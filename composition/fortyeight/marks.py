"""Intersect the paid events after all comparable pairs of renewal swaps."""

from collections import Counter

from ..fortyfive.common import get
from ..thirtythree.marks import m, renew, replay


def run(times, inputs, policy=None):
    _, games = m.prepare()
    game = games[14]
    states, bit, _ = game[0]
    _, (skip, delay, rent, bound, (count, peak, seq)), _ = get("marks")[-1]
    assert [skip, delay, rent, bound, count, peak] == [3, 1, 0, 18, 6, 18]
    assert replay(game, 4, 1, seq, 2, 0, 2, 3)[0] == peak

    def audit(place=None, mask=0, exchange=None):
        log = []
        nodes = {}
        it = iter(seq)

        def visit(s, path, used, warm, cert):
            a = next(it)
            if a == -2:
                return max(visit(s, path + [-1 - h], used, warm, cert) for h in (0, 1))
            if not a:
                return 0
            x, keep = divmod(a, 4)
            need = int(bool(x & bit)) + 2 * int(bool(x & (bit >> 1)))
            reset = bool(used & x)
            if exchange and tuple(path) in exchange:
                assert reset and keep in (1, 2)
                keep = 3 - keep
            nodes[tuple(path)] = [warm, cert, x, need, keep, reset]
            extra = 0
            grant = (
                place.get(tuple(path), 0)
                if isinstance(place, dict)
                else (mask if path == place else 0)
            )
            if grant:
                assert not grant & ~(warm & ~cert)
                cert |= grant
                extra = grant.bit_count()
            q = (need | keep) & warm & ~cert if reset else 0
            if q:
                log.append([path, q])
            cost = (
                x.bit_count()
                + bool(keep)
                + ((need & ~warm).bit_count())
                + q.bit_count()
                + extra
            )
            groups = Counter()
            for i, t in enumerate(states):
                if s >> i & 1:
                    groups[(x & t).bit_count()] |= 1 << i
            return cost + max(
                visit(
                    groups[y],
                    path + [y],
                    x if reset else x | used,
                    keep,
                    renew(cert, warm, keep, reset, 2),
                )
                for y in sorted(groups)
            )

        z = visit((1 << len(states)) - 1, [], 0, 1, 0)
        assert next(it, None) is None
        return z, log, nodes

    z, L, N = audit()
    assert z == peak and sum(q.bit_count() for _, q in L) == count

    events = [p for p, v in N.items() if v[-1] and v[4] in (1, 2)]
    if policy:
        return policy(events, audit)
    from itertools import combinations

    out = []
    common = None
    for a, b in combinations(events, 2):
        if b[: len(a)] != a:
            continue
        h, log, _ = audit(exchange=(a, b))
        out.append([a, b, h, sum(x.bit_count() for p, x in log)])
        fees = {(tuple(p), i) for p, x in log for i in range(2) if x >> i & 1}
        common = fees if common is None else common & fees
    return {"rows": out, "common": sorted(common or ())}
