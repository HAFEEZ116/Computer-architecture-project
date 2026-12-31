"""The cache itself."""

from collections import namedtuple

from simulator.address_decoder import AddressDecoder
from simulator.cache_set import CacheSet
from simulator.replacement import create_policy

# information about one memory access (useful for testing and debugging)
AccessResult = namedtuple(
    "AccessResult",
    ["hit", "block_number", "tag", "set_index", "line", "offset"])


class Cache:
    """A cache made of one or more sets."""

    def __init__(self, config):
        self.config = config
        self.decoder = AddressDecoder(config)
        policy = create_policy(config.policy, config.seed)
        self.sets = [CacheSet(config.ways, policy)
                     for _ in range(config.num_sets)]

    def access(self, address):
        """Access one byte address and return an AccessResult.

        "line" is the line number inside the set.
        """
        block_number, tag, set_index, offset = self.decoder.decode(address)
        hit, line = self.sets[set_index].access(tag)
        return AccessResult(hit, block_number, tag, set_index, line, offset)
