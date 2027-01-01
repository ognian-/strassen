"""One physical retirement on the second installation."""

from ..sixty.joint import ADVANCED
from ._write import emit
from .retire import A, panel


def run():
    return panel(ADVANCED, A + ["1046", "o1256"], 10, ["1046", "6012", "1026"])


if __name__ == "__main__":
    emit(run)
