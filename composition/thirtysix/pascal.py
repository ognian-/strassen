from ..thirtyfive import pascal
from .common import get


def run(times, inputs):
    z = pascal.run(times, inputs, True)
    # First three independent operations label the braid axes.
    z["windows"] = [q["cycles"] for q in get("links", inputs)]
    return z
