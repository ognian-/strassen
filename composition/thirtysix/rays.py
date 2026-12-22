from ..thirtyone.pencil import check, kernel, project, f, extra
from .common import get


def run(times, inputs):
    result = []
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    F = [set(map(tuple, g)) for g, *_ in get("fox")["repairs"]]
    for H, bad, *rest in get("fox", inputs)[0]:
        if bad:
            continue
        rows = [f.bank() + extra(sorted(S | set(map(tuple, H)))) for S in F]
        rays = {}
        proved = []
        open_ = []
        for i, *cut in rest[-1]:
            q = [v for j, v in enumerate(rows[i]) if j not in cut]
            if check(q, 1000003) == 3:
                proved.append(-1)
                continue
            for j in range(21):
                n, u = kernel(q + [[int(j == h) for h in range(21)]])
                if (
                    n != 1
                    or not u
                    or not all(
                        a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, u) if z
                    )
                ):
                    continue
                k = sum(bool(x) for x in u)
                if k in [1, 2] and check(q, 1000003, 3 - k) == 3:
                    if u not in rays:
                        rays[u] = project(u, planes)
                    proved.append(list(rays).index(u))
                    break
            else:
                proved.append(-2)
                open_.append([i, cut])
        result.append([H, list(rays.items()), proved, open_])
    return result
