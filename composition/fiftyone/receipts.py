"""Two ordered receipts on a registered bridge. Exact restricted walks."""

from collections import deque

from ..fortyeight.links import links
from .common import old


def analyze(G, orig, seed, x, y):
    # Stage one issues a receipt only on crossing x->y. Stage two requires
    # a receipt at x on return. The target absorbs immediately.
    assert x in G and y in G and x != y
    terminals = orig - seed
    free = {u[1] for u in orig}

    def route(u, targets, paid, limit, ban=None):
        queue = deque([(u, paid, [u])])
        seen = set()
        while queue:
            v, S, P = queue.popleft()
            if v in targets:
                return P, S
            if (v, S) in seen or v in terminals:
                continue
            seen.add((v, S))
            for w in sorted(G[v]):
                if (v, w) == ban:
                    continue
                N = S if w[1] in free else S | {w[1]}
                if len(N) <= limit:
                    queue.append((w, N, P + [w]))

    pre = min(
        (
            P
            for u in sorted(seed)
            if (r := route(u, {x}, frozenset(), 0))
            for P in [r[0]]
        ),
        key=len,
    )
    assert x not in terminals and y not in terminals
    log = []
    for limit in (2, 3, 4):
        S = frozenset({y[1]})
        assert y[1] not in free

        # The full suffix must include x before any delivery. BFS on phase.
        def deliver(reuse, limit=limit, S=S):
            queue = deque([(y, False, S, [y])])
            seen = set()
            while queue:
                v, b, P, L = queue.popleft()
                if (v, b, P) in seen:
                    continue
                seen.add((v, b, P))
                if v in terminals:
                    if b:
                        return [len(pre) + len(L) - 1, pre + L]
                    continue
                choices = set(G[v])
                if v == y:
                    choices.discard(x)
                    if reuse:
                        choices.add(x)
                for w in sorted(choices):
                    R = P if w[1] in free else P | {w[1]}
                    if len(R) <= limit:
                        queue.append((w, b or w == x, R, L + [w]))

        a, b = deliver(True), deliver(False)
        log.append([limit, a, b])
    return log


def run(times, inputs):
    log = []

    def visit(orig, seed, G, mode):
        if orig and orig != seed:
            rows = old("links")[len(log)][1][1]
            _, _, x, y, *_ = rows[0][-1][0]
            x, y = [(t[0], tuple(t[1]), t[2]) for t in (x, y)]
            log.append([mode, analyze(G, orig, seed, x, y)])

    links.run(times, inputs, visit)
    return log
