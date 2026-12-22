from ..thirtythree import policies


def run(times, inputs):
    return dict(
        execution=policies.execution(times, 3),
        budgets=policies.guarded(inputs, 3),
    )
