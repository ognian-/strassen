"""What reaches the old registers only after a new settlement?"""

import json

from .anypair import alphabet, replay

REQUIRES = ("anypair",)


def run(times, inputs):
    result = replay(*alphabet(), recover=True)
    old = json.loads((inputs / "anypair.json").read_text())
    assert result["trial"][:2] == old["trial"][:2]
    expand, orig, back, full, *rows = result["trial"][2:]
    assert orig == ["reach", 1, 0, 119187, 437588]
    assert full == ["reach", 0, 0, 281728, 1098737]
    assert len(rows) == 40
    assert all(r[0] == "trace" and r[3] <= 630 for r in rows)
    return {"size": expand, "old": orig, "backward": back, "new": full, "traces": rows}
