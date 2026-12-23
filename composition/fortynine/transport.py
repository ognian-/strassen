"""Release one selected request and match a simultaneous common representative."""

from ..fortyeight.transport import run as match


def run(times, inputs):
    result = match(times, inputs, True)
    H, K = result["bases"]
    assert H == K == [11]
    rows = []
    for a, b, _, pairs, s, t in result["rows"]:
        assert len(t) == b and len(s) == a
        trials = []
        for j in range(b):
            pending = s[:]
            common = []
            for y in t[:j] + t[j + 1 :]:
                x = next((x for x in pending if x ^ y in (0, 11)), None)
                if x is None:
                    break
                pending.remove(x)
                h = min(x, x ^ 11)
                assert h in (y, y ^ 11)
                common.append([x, y, h])
            else:
                trials.append([j, common])
        rows.append([a, b, len(pairs), trials])
    return rows
