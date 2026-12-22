from ..thirtyfour.fold import triple, replay
from .common import get, past


def run(times, inputs):
    z = get("fold")
    best = min(z["triples"], key=lambda t: t[1])
    arms = [r for r in past(32, "fold")["literal"] if r[1] in best[0]]
    out = []
    for a, (x, y, n, g, h, _) in enumerate(arms):
        for j, q in enumerate(g):
            if len(q) < 2:
                continue
            u = g[:] + [q[1:]]
            u[j] = q[:1]
            v = [r[:] for r in h] + [h[j][:]]
            incoming = [
                (k, i) for k, r in enumerate(v) for i, t in enumerate(r) if t == j
            ]
            # Both copies have literal starts. Every label is used,
            # hence the two outgoing rows must coincide.
            slots = [(k, i) for k, i in incoming if k < n]
            # For each possible identification with either other arm
            # follow every word to a fixed point. Each shared transition
            # into the split state forces one Boolean value.
            faces = [r for r in arms if r[1] != y]
            base = triple(faces)[0] + len(u)
            conditions = []
            for slot, G in enumerate(u):
                terms = set()
                for _, _, _, gs, vs, _ in faces:
                    if G not in gs:
                        continue
                    seen = set()
                    todo = [(slot, gs.index(G))]
                    mask = val = 0
                    while todo:
                        b, c = todo.pop()
                        if (b, c) in seen:
                            continue
                        seen.add((b, c))
                        if u[b] != gs[c]:
                            break
                        failed = False
                        for i, (d, e) in enumerate(zip(v[b], vs[c])):
                            if d == j:
                                bit = 1 << slots.index((j if b == n else b, i))
                                w = n if gs[e] == u[n] else j
                                if mask & bit and bool(val & bit) != (w == n):
                                    failed = True
                                    break
                                mask |= bit
                                if w == n:
                                    val |= bit
                                d = w
                            todo.append((d, e))
                        if failed:
                            break
                    else:
                        terms.add((mask, val))
                if (0, 0) in terms:
                    base -= 1
                elif terms:
                    conditions.append(sorted(terms))
            costs = [
                (base - sum(any(i & m == z for m, z in q) for q in conditions), i)
                for i in range(1 << len(slots))
            ]
            cost, idx = min(costs)
            bits = [(idx >> i) & 1 for i in range(len(slots))]
            new = arms[:]
            for (k, i), b in zip(slots, bits):
                v[k][i] = n if b else j
            v[n] = v[j][:]
            new[a] = [x, y, n + 1, u, v, None]
            r, cl, go = triple(new)
            assert r == cost, (r, cost)
            for t, k, m, gs, vs, _ in new:
                replay(t, k, gs, vs)
                assert all(
                    go[cl[k, slot]] == [cl[k, b] for b in row]
                    for slot, row in enumerate(vs)
                )
            out.append([y, j, len(slots), cost, len(costs), bits, slots])
    return out
