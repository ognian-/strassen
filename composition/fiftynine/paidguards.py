"""Price the order in which the observer can buy a correction."""

from functools import cache

from ..fiftyseven.rightsets import read


def temporal():
    from ..thirtytwo.larch import R

    # Inspect before using any action labels.
    inspected = []
    for path in sorted(R.glob("larch3-A*-B*.*")):
        v = int(path.name.split("-A")[1].split("-")[0])
        if v == 32 or v > 38:
            inspected.append(
                [
                    path.name,
                    sorted(
                        str(f.relative_to(R))
                        for f in path.glob("**/prefix-*/native.tsv")
                    ),
                ]
            )
    old = read("movement_prices", 58)["addresses"]
    cohorts = read("latereward")["cohorts"]
    H = tuple(sorted(old["sizes"]))
    assert all(
        r["H"] == h and r["gap"] == g
        for (_, r, _, _), h, g in zip(cohorts, old["sizes"], old["hits"], strict=True)
    )
    trained = [
        sum(t["H"] for _, _, s, t in cohorts if s["gap"]),
        sum(t["gap"] for _, _, s, t in cohorts if s["gap"]),
        sum(t["gap"] for _, _, s, t in cohorts if not s["gap"]),
    ]
    assert trained == [6, 0, 2]

    @cache
    def records(h, k):
        if not k:
            return 1
        if k > len(h):
            return 0
        return records(h[1:], k) + h[0] * records(h[1:], k - 1)

    def bits(t):
        return (t - 1).bit_length() if t else 0

    @cache
    def atomic(h, k):
        if not k:
            return 0
        if k == len(h):
            return sum(map(bits, h))

        def cost(i):
            rest = h[:i] + h[i + 1 :]
            return bits((1 << atomic(rest, k)) + h[i] * (1 << atomic(rest, k - 1)))

        return min(cost(i) for i in range(len(h)) if not i or h[i] != h[i - 1])

    def solve(s, k, lo, hi):
        from pathlib import Path
        from subprocess import check_output
        from tempfile import TemporaryDirectory

        path = Path(__file__).with_name("_paidgroup.cpp")
        with TemporaryDirectory() as temp:
            exe = Path(temp) / "questions"
            check_output(["g++", "-std=c++17", "-O2", path, "-o", exe])

            def check(z, j, a, b):
                request = " ".join(map(str, (len(z), j, a, b, *z))) + "\n"
                lines = check_output([exe], input=request.encode()).splitlines()
                optimum, cases = map(int, lines[0].split())
                chosen = {}
                for line in lines[1:]:
                    h, t, v, i, m = map(int, line.split())
                    sizes = []
                    while h:
                        sizes.append(h & 15)
                        h >>= 4
                    chosen[tuple(sizes), t, v] = (i, m)
                return optimum, cases, chosen

            # Singletons need all but the last. Independent known productive
            # cohorts have additive integer question depths.
            assert check((1,) * 11, 6, 0, 10)[0] == 10
            assert check((5, 7, 9), 3, 0, 10)[0] == 10
            return check(s, k, lo, hi)

    count = records(H, 6)
    assert count == 185464547
    fixed = atomic(H, 6)
    limit, checked, decisions = solve(H, 6, bits(count), fixed)
    # Extract the reachable part, including all negative and positive replies.
    traces = {}

    def replay(h, k, b):
        assert b >= 0
        if (h, k, b) in traces:
            return
        if not k or k == len(h):
            assert not k or sum(map(bits, h)) <= b
            return
        i, m = decisions[h, k, b]
        t = h[:i] + h[i + 1 :]
        n = tuple(sorted(t + ((h[i] - m,) if h[i] > m else ())))
        assert 0 < m <= h[i] and m * records(t, k - 1) + records(n, k) == records(h, k)
        traces[h, k, b] = [i, m]
        replay(t, k - 1, b - 1 - bits(m))
        replay(n, k, b - 1)

    replay(H, 6, limit)
    return {
        "inspected": inspected,
        "trained": trained,
        "sizes": H,
        "count": count,
        "bits": bits(count),
        "atomic": fixed,
        "adaptive": limit,
        "single": sum(H) - 1,
        "checked": checked,
        "tree": sorted(traces.items()),
    }


def script(cost, actual, fees, receipt, cap, bar):
    """Minimize on A alone. Evaluate the same decisions at B costs."""
    import numpy as np

    from ..fiftyseven.calibrate import MS

    inf = 10**17

    def choose(*options):
        opt = options[0]
        for x in options[1:]:
            opt = np.where((opt[0] <= x[0])[None, :, :], opt, x)
        return opt

    def pay(a, d, net=None):
        net = d * MS if net is None else net
        out = np.full_like(a, inf)
        if d <= cap:
            out[:, :, d:] = (
                a[:, :, : cap + 1 - d] + np.array([d * MS, net, net])[:, None, None]
            )
        return out

    def stop(i, amount=0, net=0):
        out = np.empty((3, 3, cap + 1), dtype=np.int64)
        out[0] = amount * MS - bar[i]
        out[1] = net
        out[2] = net - bar[i]
        return out

    normal = before = post = stop(9)
    lag = [normal] * 3
    fixed = [normal] * 9
    profile = []
    for i in reversed(range(9)):
        buy, now = fees[i]
        early_actual, now_actual = [2 * x for x in receipt[i][-2:]]

        def stage(
            tail,
            forced=None,
            *,
            i=i,
            buy=buy,
            now=now,
            now_actual=now_actual,
            early_actual=early_actual,
        ):
            # forced can be a fixed blind action or -1 for a refitted blind response
            options = []
            late = pay(tail, 70)
            for mask in range(4):
                due = 40 * mask.bit_count()
                future = [tail, tail if mask & 1 else late, tail if mask & 2 else late]

                def decide(r, actions, *, future=future):
                    return choose(
                        *(
                            future[a]
                            + np.array([cost[i][r][a], 0, actual[i][r][a]])[
                                :, None, None
                            ]
                            for a in actions
                        )
                    )

                if forced is None:
                    sight = np.maximum.reduce([decide(r, range(3)) for r in range(3)])
                    blind = choose(decide(3, range(3)), pay(sight, now, now_actual))
                else:
                    blind = sight = decide(3, range(3) if forced == -1 else [forced])

                def expiry(yes, *, blind=blind):
                    q = yes.copy()
                    if i:
                        q[:, 1:] = np.maximum(yes[:, 1:], blind[:, :-1])
                    return q

                defer = pay(expiry(blind), due)
                if i:
                    defer = np.maximum(defer, stop(i))
                options.append(defer)
                if i:
                    net = due * MS + early_actual
                    pending = pay(expiry(sight), buy + due, net)
                    options.append(np.maximum(pending, stop(i, buy + due, net)))
            return options

        blackout = stage(normal, -1)
        blind = choose(*blackout)

        def pair(left, right):
            return choose(*(np.maximum(x, y) for x, y in zip(left, right, strict=True)))

        pre = np.maximum(choose(*stage(before)), blind)
        paid = pair(stage(post), blackout)
        advance = [stage(c) for c in lag]
        wait = []
        for j in range(3):
            void = stage(normal, j)
            wait.append(choose(*(pair(s, void) for s in advance)))
        for t in range(i, 9):
            fixed[t] = blind if i == t else choose(*stage(fixed[t]))
        normal = choose(*stage(normal))
        lag, before, post = wait, pre, paid
        root = [int(x[0, -1, -1]) for x in lag]
        assert (
            int(normal[0, -1, -1])
            <= int(before[0, -1, -1])
            <= int(post[0, -1, -1])
            <= min(root)
        )
        profile.append([i, root, root.index(min(root))])
    values = [
        list(map(int, x[:, -1, -1])) for x in (normal, before, post, choose(*lag))
    ]
    public = [int(x[0, -1, -1]) for x in fixed]
    assert values[0][0] <= max(public) <= values[1][0]
    return values, public, profile[::-1]


def displays():
    from ..fiftyseven._displaygame import bands, prices
    from ..fiftyseven.calibrate import MS, fit, gain

    old = read("movement_prices", 58)["display"]
    validation = read("validation", 57)
    A, B = [validation[q]["old"]["runs"] for q in ("a", "b")]
    cal = read("calibrate", 57)
    assert cal["envelopes"] == fit(A)
    reference = read("movement", 57)["display"]
    actual = prices([(gain(r[1], False),) for r in B])
    out = []
    for group, kind, cap, missed, bar, check, _ in old["prepaid"]:
        if group == "both":
            continue
        fees = reference["measured_ms"] if cap == 600 else old["ceilings"]
        data = prices(bands(cal, False, group, kind))
        values, public, profiles = script(data, actual, fees, B, cap, bar)
        assert [x[0] for x in values[:3]] == check
        if cap == 600:
            control = next(
                x for x in reference["exit"] if x[:3] == [False, group, True]
            )
            assert public == control[5]
        out.append(
            [
                group,
                kind,
                cap,
                values,
                public,
                profiles,
                [v[0] <= 5201 * MS for v in values],
                [v[1] <= 600 * MS for v in values],
            ]
        )
    return out


def run(times, inputs):
    return {"temporal": temporal(), "display": displays()}
