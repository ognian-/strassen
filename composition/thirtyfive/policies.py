from ..thirtythree import policies


def run(times, inputs):
    return dict(
        execution=policies.execution(times, 2),
        budgets=policies.guarded(inputs, 2),
    )
