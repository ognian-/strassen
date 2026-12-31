"""Integral generators of rational relations between dated signed walks."""


def sub(v, a, w, b):
    row = {t: x * a for t, x in v.items()}
    for t, x in w.items():
        y = row.get(t, 0) - b * x
        if y:
            row[t] = y
        else:
            row.pop(t, None)
    return row


class Integer:
    """Row lattice by unimodular elimination, carrying signed loop witnesses."""

    def __init__(self):
        self.basis = {}

    def add(self, v, word):
        while v:
            i = min(v)
            if i not in self.basis:
                self.basis[i] = v, word
                return None
            b, tag = self.basis[i]
            q, r = divmod(v[i], b[i])
            if q:
                v, word = sub(v, 1, b, q), sub(word, 1, tag, q)
            if r:
                self.basis[i] = v, word
                v, word = b, tag
        return word

    def residual(self, v):
        while v:
            i = min(v)
            if i not in self.basis:
                return v
            b, _ = self.basis[i]
            q, r = divmod(v[i], b[i])
            if r:
                return v
            v = sub(v, 1, b, q)
        return v

    def rows(self):
        return [v for i, (v, w) in sorted(self.basis.items())]


def build(rows):
    a = Integer()
    for r in rows:
        a.add(r, {})
    return a


def basis_groups(loops, law):
    dims = {}
    for j, group in loops.items():
        local = Integer()
        if law == "old-fixed":
            lat = Integer()
            for row in group:
                w = local.add({i: x for i, x in row.items() if i <= 310}, row)
                if w:
                    assert min(w) > 310
                    lat.add(w, {})
            local = lat
        else:
            for v in group:
                local.add(
                    {
                        i: x
                        for i, x in v.items()
                        if law == "all" or (i > 310) == (law == "exterior")
                    },
                    {},
                )
        dims[j] = local.rows()
    return dims


def dependence(data, names):
    calc = Integer()
    for j in names:
        for i, v in enumerate(data[j]):
            w = calc.add(v, {(j, i): 1})
            if w:
                yield w


def audit(data, names, pair):
    from itertools import combinations

    links = list(dependence(data, names))
    sublat = build(w for ij in combinations(names, 2) for w in pair[ij])
    residue = [sublat.residual(v) for v in links]
    gaps = [v for v in residue if v]
    return (len(links), len(links) - len(sublat.basis), len(gaps))


def time_course(inputs):
    """Filter by maximum length of a root excursion, allowing repetition."""
    from itertools import combinations

    dates = sorted({d for length, d, row in inputs})
    alg = {(d,): Integer() for d in dates}
    alg.update({p: Integer() for p in combinations(dates, 2)})
    alg[tuple(dates)] = Integer()
    two = Integer()
    full = []
    out = []
    for i, (l, d, v) in enumerate(inputs):
        # A pivot in the newest coordinate is useful for tracking
        # relations supported on one or two dates.
        t = {-i: 1}
        for key, state in alg.items():
            if d not in key:
                continue
            w = state.add(v, t)
            if w:
                if len(key) == len(dates):
                    full.append(w)
                elif len(key) == 2:
                    two.add(w, {})
        if i + 1 < len(inputs) and inputs[i + 1][0] == l:
            continue
        r = [len(alg[(j,)].basis) for j in dates]
        gap = len(full) - len(two.basis)
        fails = []
        if gap or any(abs(z[i]) != 1 for i, (z, _) in two.basis.items()):
            fails = [q for q in full if two.residual(q)]
        assert gap == 0 or fails
        rel = sum(r) - len(alg[tuple(dates)].basis)
        pairs = [
            len(alg[(a,)].basis) + len(alg[(b,)].basis) - len(alg[a, b].basis)
            for a, b in combinations(dates, 2)
        ]
        out.append([l, r, rel, gap, int(bool(fails)), pairs])
    return out
