from ..twentynine.triples import extend
from .common import old


def run(times, inputs):
    result = extend(times, inputs, old("triples")["coverage"])
    assert sorted([list(key) + [n] for key, n in result["spaces"]]) == sorted(
        [key + [n] for key, n in old("triples")["spaces"]]
    )
    return result
