"""Exact finite action of common pure substitutions on frame assignments."""

from collections import Counter

from ..lvi_pilot import transport as t


def tr(z):
    return sum(int(a == i) - int(a == -i) for i, a in enumerate(z, 1))


def generators(n=3):
    """Schreier generators with chronological Artin word labels."""
    start = tuple(range(n))
    path = {start: ()}
    pending = [start]
    gens = set()
    for a in pending:
        for i in range(1, n):
            b = a[: i - 1] + (a[i], a[i - 1]) + a[i + 1 :]
            if b not in path:
                pending.append(b)
                path[b] = path[a] + (i,)
            else:
                g = list(path[a] + (i,) + tuple(-v for v in reversed(path[b])))
                # Symmetric pair at the join can be cancelled.
                stack = []
                for v in g:
                    if stack and stack[-1] == -v:
                        stack.pop()
                    else:
                        stack.append(v)
                if stack:
                    gens.add(tuple(stack))
    return sorted(gens, key=lambda x: (len(x), x))


class Group:
    def __init__(self):
        G = [t.I]
        words = [""]
        for j, a in enumerate(G):
            for name, g in zip("ABC", [t.A, t.B, t.C], strict=True):
                z = t.compose(g, a)
                if z not in G:
                    G.append(z)
                    words.append(words[j] + name)
        self.G = G
        self.words = words
        d = {v: i for i, v in enumerate(G)}
        self.times = [[d[t.compose(g, h)] for h in G] for g in G]
        self.inv = [d[t.inverse(g)] for g in G]
        self.tr = [tr(z) for z in G]
        self.cls = [
            min(d[t.compose(t.compose(h, g), t.inverse(h))] for h in G) for g in G
        ]
        self.gen = generators()

    def frame(self, b):
        return 0, self.words.index("B"), self.words.index("AA"), b

    def read(self, images, word):
        u = 0
        for v in word:
            c = images[abs(v) - 1]
            u = self.times[c if v > 0 else self.inv[c]][u]
        return u

    def action(self, state, motion):
        """l is inactive. The generators here are numbered 1 and 2 on r,m,b."""
        x = list(state)
        for v in reversed(motion):
            i = abs(v)
            a, b = x[i : i + 2]
            if v < 0:
                x[i : i + 2] = b, self.times[self.times[b][a]][self.inv[b]]
            else:
                x[i : i + 2] = self.times[self.times[self.inv[a]][b]][a], a
        return tuple(x)

    def orbit(self, starts):
        root = tuple(starts)
        found = {root: ()}
        pending = [root]
        for node in pending:
            for g in self.gen:
                nxt = tuple(self.action(v, g) for v in node)
                if nxt not in found:
                    pending.append(nxt)
                    found[nxt] = g + found[node]
        return found

    def differences(self, f, u, v):
        a, b = self.read(f, u), self.read(f, v)
        flags = []
        for _ in range(3):
            flags.append(
                3
                if self.tr[a] != self.tr[b]
                else 2
                if self.cls[a] != self.cls[b]
                else int(a != b)
            )
            a, b = self.times[a][a], self.times[b][b]
        return tuple(flags)

    def audit(self, u, v, group):
        orbit = self.orbit([self.frame(j) for j in group])
        histogram = Counter()
        for fs in orbit:
            flags = [self.differences(f, u, v) for f in fs]
            histogram[tuple(map(max, zip(*flags, strict=True)))] += 1
        return {
            "images": [self.words[j] for j in group],
            "size": len(orbit),
            "histogram": [[*k, v] for k, v in sorted(histogram.items())],
            "best": list(map(max, zip(*histogram, strict=True))),
            "worst": list(map(min, zip(*histogram, strict=True))),
        }
