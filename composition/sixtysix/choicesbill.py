"""One more public word and a physical check of the mixed permissions."""

from ..sixtyfive.choicespublic import WORDS, fail, fork, formula, past
from ._write import emit


def run():
    F = fork(5)
    extra = past(65, "choiceslive")["word"]
    bans = past(65, "choicespublic")["big"][3]
    legal = bans + [(i, j) for i in range(24) for j in range(24) if i != j]
    seq = extra[:]
    trace = []
    while True:
        candidates = []
        for i in range(len(seq)):
            u = seq[:i] + seq[i + 1 :]
            candidates.append(fail(F, bans, u)[0])
        if not any(candidates):
            break
        j = max(range(len(seq)), key=candidates.__getitem__)
        trace.append([seq, candidates])
        seq = seq[:j] + seq[j + 1 :]
    print(seq, flush=True)
    words = WORDS + [extra] + ([seq] if seq != extra else [])
    study = formula(F, words)
    rows = []
    if study[2]:
        marks = study[3]
        z = marks + [(i, j) for i in range(24) for j in range(24) if i != j]
        assert all(any(m[i] == j for i, j in marks) for m in F[-1])
        rows = [fail(F, z, t)[0] for t in words]
    print(rows, flush=True)
    return {
        "result": study,
        "trials": trace,
        "reduced": seq,
        "old": [fail(F, d, seq)[0] for d in (bans, legal)],
        "new": rows,
    }


if __name__ == "__main__":
    emit(run)
