"""Tiny demo module for the Guildmas sweep.

The TODOs below are intentional demo fixtures: they give the first
nightly run something real (and festive) to find on the Naughty list.
"""


def greet(name: str) -> str:
    name = name.strip()
    if not name:
        # TODO: return a festive default greeting instead of raising
        raise ValueError("name is required")
    return f"Happy Guildmas, {name}!"


def farewell(name: str) -> str:
    return f"See you next Guildmas, {name}."
