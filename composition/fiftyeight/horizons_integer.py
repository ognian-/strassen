"""LVIII extended integer tests on actual populations, analytic panels and slopes."""

from time import process_time

from ._horizons_annuli import annuli
from ._horizons_freq import prices
from ._horizons_waves import waves


def run(times, inputs):
    result = {}
    for name, p in [("spares", prices), ("slopes", annuli), ("bands", waves)]:
        start = process_time()
        result[name] = p()
        times[name] = process_time() - start
    return result
