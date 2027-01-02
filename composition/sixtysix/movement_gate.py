"""When and how must the gate change at seven gain switches?"""

from itertools import permutations

from ..sixtyone import movement_nineteen as p
from ._write import emit


def gains(y, w, a, cap=7):
    G = {(g, 0): 0 for g in range(1, 13)}
    for t, i in zip(y, w):
        new = {}
        for (g, z), e in G.items():
            for h in range(1, 13):
                k = z + (h != g)
                l = e + (h * p.Q[i][a] % 13 != t)
                if k <= cap and l <= 4:
                    new[h, k] = min(l, new.get((h, k), 5))
        G = new
    return G


def triples(w, y, cap):
    # Reserve top, given the same observed word, with individual caps.
    T = [gains(y, w, a, cap) for a in range(4)]
    critical = []
    for j, (a, b) in enumerate(p.RIVALS):
        for (g, k), m in T[a].items():
            for (h, l), n in T[b].items():
                assert k + l + m + n >= 12
                if k + l + m + n == 12:
                    critical.append(
                        (j, h * pow(g, -1, 13) % 13, 2 * cap - k - l, 8 - m - n)
                    )
    # Three probes are impossible if any history can pay at most two
    # changes and lies between the explanations to answer all three.
    active = []
    for word in permutations(range(14), 3):
        if all(
            not unsafe(v, [p.C[x][j] for x in word], s, e) for j, v, s, e in critical
        ):
            active.append(word)
    return sorted(set(critical)), active


def unsafe(v, row, s, e):
    for k in range(8):
        if k.bit_count() > min(2, e):
            continue
        z = v
        c = 0
        for i, r in enumerate(row):
            if k >> i & 1:
                continue
            c += z != r
            z = r
        if c <= s and c + k.bit_count() <= 2:
            return True
    return False


def run():
    output = []
    for w, (a, b), ratio, eq, cases in p.read("movement_force", 64)["fixtures"]:
        cases = []
        for split in (10, 11):
            y = [
                p.Q[i][a] if t < split else ratio[split - 1] * p.Q[i][b] % 13
                for t, i in enumerate(w)
            ]
            critical, actions = triples(w, y, 7)
            h = p.RIVALS.index((a, b))
            pres = [v for j, v, s, e in critical if h == j and e >= 2 and s >= 1]
            assert set(pres) >= set(ratio[split - 1 :])
            labels = sorted({tuple(p.C[i][h] for i in u) for u in actions})
            print(w[0], split, len(actions), labels[:5], flush=True)
            cases.append([y, critical, actions, labels])
        output.append([w, a, b, cases])
    return output


if __name__ == "__main__":
    emit(run)
