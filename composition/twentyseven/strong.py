"""Explore stronger interval propagation using nonnegative budget multipliers."""

from .integral import solver, explore, HERE


def run(times, inputs):
    src = solver().replace(
        "int main()", (HERE / "tight.inc").read_text() + "\nint main()"
    )
    src = src.replace(
        "for(wi=0;",
        "for(auto&bank:sides)for(auto&c:bank)strengthen(c,bound);\n    for(wi=0;",
    )
    return explore(times, inputs, 220, src)
