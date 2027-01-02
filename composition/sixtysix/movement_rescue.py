"""One more vulnerable address, the only failed ticket and all initial losses."""

from ._write import emit
from .movement_losses import adaptive, m, o


def run():
    _, raw, _, _ = o.old.reconstruct()
    K = o.K | {1419, 1426}
    H = m.t.bt.options(7717535748, raw)
    out = [[j, adaptive(H, K - {j})] for j in sorted(K & m.B)]
    print(out, flush=True)
    return out


if __name__ == "__main__":
    emit(run)
