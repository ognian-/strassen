"""Third order with all 3 fault budgets and common symbolic intern table."""

from ..fortyfive.chiral import solve


def run(times, inputs):
    return solve((3,))
