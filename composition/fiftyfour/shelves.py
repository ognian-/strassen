"""Rebuild complete version catalogues and verify every old word."""

from ..fiftythree._versions import allrows, prices
from ..fiftythree.versions import summary
from .common import old


def run(times, inputs):
    panel = old("versions")
    data = []
    for (K, R), i in zip(allrows(), panel["indices"], strict=True):
        t = panel["panels"][i]
        assert list(K) == t["word"]
        solve = prices(K, R)
        for word, _, _, V in t["all"]:
            assert [summary(d) for d in solve(word)] == V
        L = [
            [j, R[j][1][0][1], R[j][2][1], R[j][2][2], R[j][2][-1][0]]
            for j in sorted(set(K))
        ]
        data.append([K, L])
    return data
