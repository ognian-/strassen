from ..thirtynine.compiler import c


def canonical(plan):
    ops = plan["ops"]
    outputs = set(map(abs, plan["outputs"]))
    used = set()
    adj = {}
    for i, (_, a, b) in enumerate(ops, 19):
        for x in (abs(a), abs(b)):
            used.add(x)
            adj.setdefault(x, []).append(i)
    V = sorted(used | outputs)

    def args(i):
        return list(map(abs, ops[i - 19][1:])) if i >= 19 else []

    color = {i: int(i in outputs) for i in V}
    for _ in range(len(V)):
        C = {
            i: (
                color[i],
                tuple(sorted(color[q] for q in args(i))),
                tuple(sorted(color[q] for q in adj.get(i, ()))),
            )
            for i in V
        }
        table = {v: j for j, v in enumerate(sorted(set(C.values())))}
        after = {i: table[C[i]] for i in V}
        if after == color:
            break
        color = after
    return tuple(sorted(C.values())), color


def run(times, inputs):
    z = {}
    out = []
    for tag, _, p in c.schedules():
        sig, col = canonical(p)
        out.append([tag, z.setdefault(sig, len(z)), len(set(col.values())), len(col)])
    return out
