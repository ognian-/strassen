"""Fixed previews, eight whole permutations, and named absence replays."""

from random import Random

import numpy as np

from ..fiftythree._forests import CLUSTERS, expand, synthesize, unrank
from ..fiftythree.forests import stats
from ..fiftythree.radii import physical
from ..fortyseven.common import get
from ._reassoc import census, replay
from .common import old
from .smoothcuts import unpack


def permutations():
    labels = sorted(i for group in CLUSTERS for i in group[:-1])
    out = []
    assert len(labels) == 10
    for seed in [0, *range(54100, 54108)]:
        names = labels.copy()
        if seed:
            Random(seed).shuffle(names)
        p = dict(zip(labels, names, strict=True))
        out.append([p.get(i, i) for i in range(50, 67)])
    return out


def header():
    names = permutations()
    return str(len(names)) + "\n" + "".join(" ".join(map(str, p)) + "\n" for p in names)


def transform(k, p):
    t = synthesize(unrank(int(k)))
    names = list(range(50)) + list(p)
    ops = [None] * 48

    def rename(i):
        return names[i] if i > 0 else -names[-i]

    for i, (op, a, b) in enumerate(t["ops"], 19):
        ops[names[i] - 19] = [op, rename(a), rename(b)]
    return dict(t, ops=ops)


def inspect(k, p, row):
    t = transform(k, p)
    assert row[0] == k and row[3] == 48
    it = iter(row[11:])
    cases = []
    for _ in range(4):
        left, right = [], []
        for _ in range(49):
            for out in (left, right):
                out.append(sum(1 << int(i) for i in iter(lambda: next(it), 0)))
        path = [next(it) for _ in range(48)]
        bill = [next(it) for _ in range(4)]
        b, l, r = physical(t, tuple(path))
        assert (bill, left, right) == (list(b), l, r)
        cases.append([bill, path, l, r])
    assert not list(it)
    return cases


def score(b, floors, base):
    charges = np.column_stack([b[:, 0] + b[:, 1], b])
    delta = charges[:, :3] - floors
    assert (delta >= 0).all()
    change = charges[:, :3] - np.column_stack([base[:, 0] + base[:, 1], base[:, :2]])
    return {
        "totals": charges.sum(0).tolist(),
        "loss": delta.sum(0).tolist(),
        "max": delta.max(0).tolist(),
        "opt": (delta == 0).sum(0).tolist(),
        "wins": (change < 0).sum(0).tolist(),
        "losses": (change > 0).sum(0).tolist(),
        "joint_gain_separate_loss": int(
            ((change[:, 0] < 0) & (change[:, 1:].max(1) > 0)).sum()
        ),
        "reversals": [
            int((change[:, 0] < 0).sum()),
            int(((change[:, 0] < 0) & (b[:, 2:].sum(1) > base[:, 2:].sum(1))).sum()),
        ],
    }


def describe(w, F):
    work, opening, n = w[:, :3].T
    ok = n == 48
    R = w[ok]
    q = R[:, 6]
    base = R[:, 10:14]
    pre = R[:, 14:18]
    late = R[:, 18:22]
    wide = R[:, 22:26]
    sold = np.where((q <= 2048)[:, None], pre, base)
    extra = np.minimum(q, 2048)
    names = ["original", "preview", "after", "whole", "sold"]
    return {
        "n": len(w),
        "complete": len(R),
        "inspection": int(work.sum()),
        "opening": int(opening.sum()),
        "max_original": int(work.max()),
        "same_order": int(R[:, 3].sum()),
        "probe_totals": R[:, 5:10].sum(0).tolist(),
        "probe_maxima": R[:, 5:10].max(0).tolist(),
        "refused": int((q > 2048).sum()),
        "billed": int(extra.sum()),
        "earlier": stats(late[:, :2].sum(1) - pre[:, :2].sum(1)),
        **{
            name: score(a, F[ok], base)
            for name, a in zip(names, [base, pre, late, wide, sold], strict=True)
        },
    }


def run(times, inputs):
    z = get("later", inputs)
    assert (
        z["first"] == 18
        and max(
            t["radius"]
            for t in z["trials"]
            if t["frozen"] == 18 and t["peak"][3] <= 2048
        )
        == 4
    )
    price = expand(old("forests")["index"]).min(1)
    K = np.flatnonzero(price)
    F = np.column_stack((price[K], unpack(get("smoothcuts", inputs))))
    seen = np.isin(K, old("focus")["ids"][:1952])
    names = permutations()
    d = census("renamed", K, header(), 1 + 26 * len(names))[:, 1:].reshape(
        len(K), len(names), 26
    )
    assert np.all(d[:, 0, 2] == 48)
    chosen = {}
    groups = []
    for j, w in enumerate(d.transpose(1, 0, 2)):
        failed = w[:, 2] != 48
        a = w[:, 10:12]
        b = w[:, 14:16]
        orig = a.sum(1)
        replayed = b.sum(1)
        changed = (d[:, 0, 10:12] != a).any(1) & ~failed

        def event(label, cond, j=j):
            if label not in chosen and np.any(cond):
                chosen[label] = [int(K[cond][0]), j]

        event("failure", failed)
        event("changed", changed)
        event("tradeoff", (replayed < orig) & (b > a).any(1))
        event("refusal", w[:, 6] > 2048)
        event("late", w[:, 18:20].sum(1) > replayed)
        event("path", w[:, 3] == 0)
        if not j:
            for label, A in [
                ("saving", orig - replayed),
                ("waiting", w[:, 18:20].sum(1) - replayed),
                ("peak", w[:, 6]),
                ("excess", replayed - F[:, 0]),
            ]:
                chosen[label] = [int(K[A.argmax()]), j]
        groups.append(
            {
                "seed": 54099 + j if j else 0,
                "names": names[j],
                "changed": int(changed.sum()),
                "all": describe(w, F),
                "held": describe(w[~seen], F[~seen]),
                "failures": K[failed].tolist(),
            }
        )
    base = groups[0]["all"]
    assert base["inspection"] == 162150610 and base["original"]["loss"][0] == 2128069
    cases = sorted(
        {
            (k, a)
            for k, j in chosen.values()
            for a in (0, j)
            if d[np.searchsorted(K, k), a, 2] == 48
        }
    )
    text = "0\n" + "".join(
        f"{k} -1 " + " ".join(map(str, names[j])) + "\n" for k, j in cases
    )
    certificates = []
    canonical = {}
    for (k, j), row in zip(cases, replay("renamed", text), strict=True):
        printed = inspect(k, names[j], row)
        actual = d[np.searchsorted(K, k), j]
        # A standalone certificate is its own first schedule. Compare
        # physical equality to the actual paired reference separately.
        assert row[1:4] + row[5:11] == actual[:3].tolist() + actual[4:10].tolist()
        assert row[4] == 1
        inverse = list(range(50)) + names[j]
        p = [inverse.index(i) for i in printed[0][1]]
        if not j:
            canonical[k] = p
        assert (canonical[k] == p) == bool(actual[3])
        assert [x[0] for x in printed] == actual[10:].reshape(4, 4).tolist()
        certificates.append([k, j, printed])
    return {"groups": groups, "chosen": chosen, "examples": certificates}
