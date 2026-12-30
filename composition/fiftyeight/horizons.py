"""LVIII. Reproduce the horizon, timing and damage certificates."""

import json
from time import process_time

from . import _horizons_dates as dates
from . import _horizons_rank as rank
from . import _horizons_rights as rights
from . import _horizons_ring as ring
from . import _horizons_turns as turns


def run(times, inputs):
    result = {}
    for name, p in [
        ("cut", turns.optimum),
        ("niven", turns.niven),
        ("slope", rights.damage),
        ("guards", rights.guards),
        ("triples", rights.tripled),
        ("splits", rights.split_bound),
        ("flags", rank.threshold),
        ("pivots", rank.pivots),
        ("jordan", rank.jordan),
        ("intersection", ring.lift),
        ("compass", ring.polar),
        ("moving", ring.moving),
        ("irregular", ring.irregular),
        ("toll", rights.toll),
        ("paths", dates.obstruction),
        ("advice", dates.advice),
        ("calendar", dates.releases),
    ]:
        start = process_time()
        result[name] = p()
        times[name] = process_time() - start
    return json.loads(json.dumps(result, default=int))
