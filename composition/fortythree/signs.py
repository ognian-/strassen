from ..fortytwo.signs import optimize, get


def run(times, inputs):
    result = []
    for i, panel in enumerate(get("walsh", inputs)):
        bank = get("walsh")[i][0]
        dup = [
            tuple(j for j, (o, *_) in enumerate(bank[2]) if k in o)
            for k in range(len(bank[0]))
        ]
        fresh = [(o, g) for o, g in panel if tuple(g) not in dup]
        winners = [
            (o, g) for o, g in fresh if not any(set(g) < set(h) for _, h in fresh)
        ]
        result.append([[o, len(g), optimize(bank, set(g))] for o, g in winners])
    return result
