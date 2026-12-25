"""Fresh physical batches for the all-date test at stride 23."""

from ..fortythree.policies import execution


def run(times, inputs):
    z = execution(times, 53000, stride=23)
    return {k: z[k] for k in ("rows", "held", "fixed", "splits")}
