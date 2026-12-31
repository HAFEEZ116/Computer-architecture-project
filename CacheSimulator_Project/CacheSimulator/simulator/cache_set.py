"""One set of the cache."""

from collections import OrderedDict


class CacheBlock:
    """One line of the cache.

    valid : False until something is loaded into the line
    tag   : tag of the memory block currently stored here
    """

    def __init__(self):
        self.valid = False
        self.tag = None

    def load(self, tag):
        """Place a memory block in this line."""
        self.valid = True
        self.tag = tag


class CacheSet:
    """A group of 'ways' cache lines that share the same index."""

    def __init__(self, ways, policy):
        self.ways = ways
        self.policy = policy
        self.blocks = [CacheBlock() for _ in range(ways)]
        # tag -> line number, so we don't have to search every line
        # (important for large fully associative caches)
        self.lines_by_tag = {}
        # line numbers in replacement order
        self.order = OrderedDict()

    def access(self, tag):
        """Look up a tag. Return (hit, line_number)."""
        if tag in self.lines_by_tag:
            line = self.lines_by_tag[tag]
            self.policy.on_hit(self.order, line)
            return True, line

        # miss: find a line for the new block
        if len(self.lines_by_tag) < self.ways:
            # lines are filled from 0 upwards, so this one is empty
            line = len(self.lines_by_tag)
        else:
            line = self.policy.choose_victim(self.order, self.ways)
            del self.lines_by_tag[self.blocks[line].tag]

        self.blocks[line].load(tag)
        self.lines_by_tag[tag] = line
        self.policy.on_load(self.order, line)
        return False, line
