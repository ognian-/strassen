"""Cross-check every forced rejection from its original host, mask and projections."""

import json
from pathlib import Path

from ..thirteen.matrix import survey


def run(times, inputs):
    jobs = []
    for panel in ["lower", "forced"]:
        for k, r in json.loads((inputs / (panel + ".json")).read_text()).items():
            lines = []
            for row in r:
                if not row[1]:
                    continue
                if panel == "forced":
                    record = [row[0], row[7], 11, row[8], *row[9:13]]
                else:
                    record = [
                        row[0],
                        row[18],
                        row[20],
                        -1,
                        *row[21 : 21 + 2 * (14 - row[20])],
                    ]
                lines.append(" ".join(map(str, record)) + "\n")
            jobs.extend((k, lines[i : i + 10]) for i in range(0, len(lines), 10))
    raw = survey("replay", jobs, times, 4, Path(__file__).parent.parent / "twentythree")
    out = {}
    for k, lines in raw.items():
        out[k] = [list(map(int, line.split())) for line in lines]
        masks = [int(v.split()[0]) for name, part in jobs if name == k for v in part]
        assert [x[0] for x in out[k]] == masks and len(masks) == len(set(masks))
    return out
