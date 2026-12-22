from .jones import search
from .common import get


def run(times, inputs):
    z = get("jones", inputs)
    assert sum(v["work"][5] for v in z["results"]) == 757473592
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7))
