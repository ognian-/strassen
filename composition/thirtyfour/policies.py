from ..thirtythree import policies


def run(times, inputs):
    return dict(
        execution=policies.execution(times, True),
        budgets=policies.guarded(inputs, True),
    )
