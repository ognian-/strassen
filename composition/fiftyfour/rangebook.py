"""Two-window outer bounds. Include all effective radii through unrestricted."""

from ._tworange import local, templates


def run(times, inputs):
    T, n = templates(30)
    clauses = [
        [k, w, p, moves] for k, L in T.items() for w, (p, moves) in sorted(L.items())
    ]
    local.cache_clear()
    return {"limits": n, "clauses": clauses, "keys": len(T)}
