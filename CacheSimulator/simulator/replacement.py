"""Replacement policies: LRU, FIFO and Random.

Every set keeps an OrderedDict called "order" that holds its line numbers.
The first entry is the next candidate to be removed.
"""

import random


class FIFOPolicy:
    """First-In, First-Out: remove the block that was loaded earliest."""

    def on_load(self, order, line):
        # a newly loaded line goes to the back of the queue
        order[line] = True
        order.move_to_end(line)

    def on_hit(self, order, line):
        # a hit does not change the loading order
        pass

    def choose_victim(self, order, ways):
        return next(iter(order))


class LRUPolicy(FIFOPolicy):
    """Least Recently Used: same as FIFO, but a hit also refreshes the line."""

    def on_hit(self, order, line):
        order.move_to_end(line)


class RandomPolicy(FIFOPolicy):
    """Random: remove any line of the set."""

    def __init__(self, seed):
        # own generator with a fixed seed gives the same result every run
        self.generator = random.Random(seed)

    def choose_victim(self, order, ways):
        return self.generator.randrange(ways)


def create_policy(name, seed):
    """Return the policy object for "LRU", "FIFO" or "RANDOM"."""
    if name == "LRU":
        return LRUPolicy()
    if name == "FIFO":
        return FIFOPolicy()
    if name == "RANDOM":
        return RandomPolicy(seed)
    raise ValueError(f"Unknown policy: {name}")
