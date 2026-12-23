"""Predict a cost drop from singleton recolourings and four child contacts."""

from time import perf_counter

from ..fortyfive.rdic import run as recolour


def run(times, inputs):
    def compare(evaluate, snapshot, trials, base, caches):
        # Scores see only patch size and the source's outgoing contacts.
        def prediction(t):
            return (abs(len(t[2]) - 4), len(t[1]), len(snapshot[t[0]][1]))

        idx = min(range(len(trials)), key=lambda i: prediction(trials[i]))
        out = []
        for addr, patch, dest, w, b, changes in trials:
            for d in caches:
                d.clear()
            start = perf_counter()
            width, bill, graphs = evaluate({addr: patch})
            assert (width, bill) == (w, b)
            local = sum(v - u for a, u, v, _ in changes if a[0] in dest)
            out.append(
                [
                    addr,
                    patch,
                    len(dest),
                    len(snapshot[addr][1]),
                    w,
                    b,
                    local,
                    len(graphs),
                    perf_counter() - start,
                ]
            )
        return dict(pick=idx, rows=out, baseline=sum(t[0] for t in base.values()))

    return recolour(times, inputs, 11807, True, trial_limit=64, audit_singles=compare)
