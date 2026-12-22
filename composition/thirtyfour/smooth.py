from ..thirtythree import smooth
from collections import Counter
from functools import cache


def run(times, inputs, save=None):
    hist = Counter()
    examples = {}

    @cache
    def audit(menu, f, g, m, r, b, z):
        same = f != g and f.at(z[0]) == g.at(z[0]) and f.at(z[-1]) == g.at(z[-1])
        sets = [[], []]
        images = [{}, {}]
        total = 0
        for x, (h, u, v) in menu(m, r).items():
            for j, t in enumerate([f, g]):
                a = t.then(h)
                if a.need > b:
                    continue
                total += 1
                sets[j].append((a.need, x))
                images[j][x] = [
                    (w, r - d, b - a.spent) for d, w in enumerate((v, u)) if w
                ]
                # One more max-plus composition in integer homogeneous coordinates.
                q = 5**t.need + 5 ** (t.spent + h.need)
                assert 5**a.need <= q and 3 * 5**t.need + 5 ** (
                    t.spent + h.need
                ) < 5 ** (a.need + 1)

        def ties(rows):
            return {x for c, x in rows if c == min(rows)[0]}

        a, d = map(ties, sets)
        diff = any(images[0][x] != images[1][x] for x in a & d)
        example = None
        if same and (a != d or diff):
            example = [
                [[x, images[j][x]] for x in sorted(t)] for j, t in enumerate([a, d])
            ]
        return total, same, a != d, diff, example

    def visit(*args):
        n, s, t, w, ex = audit(*args)
        hist["calls"] += 1
        hist["legal"] += n
        hist["equal"] += s
        hist["ties_changed"] += t
        hist["images_changed"] += w
        if s and (w or t):
            hist["equal_changed"] += 1
            if save is not None:
                save.append([args[1:], ex])
            multi = args[-1][0] != args[-1][-1]
            hist["distinct_endpoints_changed"] += multi
            examples.setdefault(str((t, w, multi)), [args[1:], ex])

    ref = smooth.run(times, inputs, visit)
    return dict(control=ref, four=hist, examples=examples)
