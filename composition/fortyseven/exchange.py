"""Price both retained successors before the fifth shared edge."""

from ..fortyfive.exchange import run as price
from .common import past


def run(times, inputs):
    log = []
    rows = price(times, inputs, margin=0, directory="fortyseven", tight=True, fifth=log)
    permits = past(45, "exchange")[-1][-1][-1]
    return dict(caps=permits[5][-5:], tariff=rows, cache=log)
