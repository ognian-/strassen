"""Shortest legal single replacements without borrowing other dates."""

from ..fiftythree.owners import sources
from ._dates import Book, solve


def run(times, inputs):
    P, L = sources()
    return [solve(Book(P, F)) for F in L]
