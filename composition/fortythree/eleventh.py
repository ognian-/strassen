"""Independent bounded exchange balls with full reconstruction data."""

import json

from ..twentyeight import double as d


def run(times, inputs):
    def get(name, index=None):
        data = json.loads((inputs / (name + ".json")).read_text())
        return {
            (k, r[0]) for k, v in data.items() for r in v if index is None or r[index]
        }

    pop = get("nine")
    win = [get("nine", 2), get("lower", 1), get("forced", 1)]
    assert (
        len(set.union(*win)) == sum(map(len, win)) and get("replay") == win[1] | win[2]
    )
    from .common import get as previous

    prev = previous("eleventh")["coverage"]
    fresh = sorted(pop - set.union(*win))
    coverage = dict(
        new=len(pop),
        rejected=list(map(len, win)),
        survivors=fresh,
        open=prev["open"] - len(pop) + len(fresh),
        sample=prev["sample"] + len(fresh),
    )
    hosts = {
        k: [list(map(int, left.split())) for left in d.encode(v).splitlines()]
        for k, v in d.variants()
    }

    profiles = set()
    rows = []
    for k, rs in json.loads((inputs / "forced.json").read_text()).items():
        picks = 0
        for line in rs:
            m = line[0]
            key = tuple(line[2:5])
            if (k, m) not in fresh or key in profiles:
                continue
            profiles.add(key)
            t = [a for i, a in enumerate(hosts[k]) if m >> i & 1]
            assert len(t) == 15
            frontier = [([], t)]
            goal = d.tensor(t)
            seen = {d.freeze(t)}
            best = (15, [], t)
            levels = []
            for depth in range(3):
                new = []
                for path, r in frontier:
                    for move, w in d.exchange(r):
                        for mode, z in enumerate([w, d.completion(w, [])]):
                            tag = d.freeze(z)
                            if tag in seen:
                                continue
                            seen.add(tag)
                            assert d.tensor(z) == goal
                            address = path + [[move, mode]]
                            best = min(best, (len(z), address, z))
                            new.append((address, z))
                levels.append([len(new), new[-1][0] if new else None])
                frontier = new
                if len(new) > 5000:
                    break
            rows.append([k, line, t, levels, best])
            picks += 1
            if picks == 2:
                break
    quotients = []
    for tag, line, terms, levels, best in rows:
        tests = []
        for axis in range(3):
            # Identify two factors by killing their sum on one leg.
            for i, j in d.combinations(range(len(terms)), 2):
                v = terms[i][axis] ^ terms[j][axis]
                if not v:
                    continue
                q = []
                for t in terms:
                    w = t[:]
                    if w[axis] & (v & -v):
                        w[axis] ^= v
                    if w[axis]:
                        q.append(w)
                start = d.completion(q, [])
                assert d.tensor(start) == d.tensor(q)
                hit = min(
                    [(len(start), [])]
                    + [
                        (len(d.completion(w, [])), list(move))
                        for move, w in d.exchange(start)
                    ]
                )
                tests.append([axis, i, j, v, len(q), len(start), hit])
                break
        quotients.append(tests)
    return dict(coverage=coverage, walks=rows, quotients=quotients)
