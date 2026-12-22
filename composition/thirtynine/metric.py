"""Interval evaluation of the connection primitive on both new bridges."""

from ..thirtyeight.metric import run as transport
from .common import get


def primitive(iv, h, x):
    R = iv.sqrt(1 + h * h)
    t = iv.sqrt(R * R + x * x)
    return h * iv.log((x + t) / R) - 2 * iv.atan2(h * x, (R + 1) * (t + R))


def run(times, inputs):
    routes = []
    for trials, _ in get("links", inputs):
        for group in trials:
            if group:
                routes.append([0, 0, 0, [[a, path] for a, b, path, orders in group], 0])
    out = []
    for perturbed in [False, True]:
        t = transport(times, inputs, perturbed, primitive, routes)
        out.append(t)
    return out
