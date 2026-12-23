"""Exchange the retained mark at a noninitial reset."""

from ..fortyfive.marks import run as replay


def search(audit, L, N):
    rows = []
    for p, r in N.items():
        parents = [p[:i] for i in range(len(p)) if p[:i] in N and N[p[:i]][-1]]
        if not parents or not r[-1] or r[4] not in (1, 2):
            continue
        peak, log, _ = audit(exchange=p)
        rows.append([peak, sum(x.bit_count() for _, x in log), parents[-1], p, r[4]])
    return dict(control=[18, len(L)], rows=sorted(rows))


def run(times, inputs):
    return replay(times, inputs, search)
