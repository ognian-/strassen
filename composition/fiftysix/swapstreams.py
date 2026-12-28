"""Fresh steering checks retaining all surviving edits, addresses and scores."""

from ..fiftyfour.steertapes import Capture, pack
from ..fiftythree.reentry import Bursts
from ..fortyfive.steering import generate
from ..fortyseven.common import past


def run(times, inputs):
    result = []
    hist = past(54, "steertapes")["series"]
    for row in hist:
        program = row[0]
        m = Capture()
        generate(56081, m if program == "burst" else Bursts(program), m)
        result.append(pack(m, program))
    return result
