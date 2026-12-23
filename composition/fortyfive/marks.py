"""Locate every paid event and test a conditional earlier renewal."""

from collections import Counter
from os.path import commonprefix

from ..thirtythree.marks import m, renew, replay
from .common import get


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
            if exchange and tuple(path) == exchange:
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
    if policy:
        return policy(audit, L, N)
    out = []
    for h in (2,):
        paths = [p for p, q in L if h & q]
        if not paths:
            continue
        for p in (commonprefix(paths), commonprefix([q for q in paths if q[0] == 2])):
            u, c, *_ = N[tuple(p)]
            offers = []
            for r in (1, 2, 3):
                if r & ~(u & ~c):
                    continue
                cost, H, _ = audit(p, r)
                offers.append(
                    [r, cost, r.bit_count() + sum(q.bit_count() for _, q in H), H]
                )
            out.append([h, p, N[tuple(p)], offers])
    return dict(events=L, tests=out)
