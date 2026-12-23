from ..fortythree import signs, walsh


def run(times, inputs):
    out = []
    for i, menu in enumerate(walsh.run(times, inputs, 3)):
        bank = signs.get("walsh")[i][0]
        dup = [
            tuple(j for j, (o, *_) in enumerate(bank[2]) if k in o)
            for k in range(len(bank[0]))
        ]
        fresh = [(o, g) for o, g in menu if tuple(g) not in dup]
        winners = [
            (o, g) for o, g in fresh if not any(set(g) < set(h) for _, h in fresh)
        ]
        rows = [[o, g, signs.optimize(bank, set(g))] for o, g in winners]
        out.append([menu, rows])
    return out
