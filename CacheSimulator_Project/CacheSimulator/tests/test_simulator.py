"""Tests with small sequences that can be checked by hand.

These are only for testing the simulator. They are NOT workload traces.
"""

import os
import tempfile
import unittest

from simulator.address_decoder import AddressDecoder
from simulator.cache import Cache
from simulator.config import CacheConfig
from simulator.engine import SimulatorEngine


def pattern(config, addresses):
    """Return a string such as 'MHM' (M = miss, H = hit)."""
    cache = Cache(config)
    return "".join("H" if cache.access(a).hit else "M" for a in addresses)


class TestSimulator(unittest.TestCase):

    def test_address_decomposition(self):
        # 4 KB, 32 B blocks, 4-way: 128 blocks, 32 sets
        decoder = AddressDecoder(CacheConfig(4096, 32, 4))
        self.assertEqual(
            (decoder.offset_bits, decoder.index_bits, decoder.tag_bits),
            (5, 5, 22))
        # (block number, tag, set, offset)
        self.assertEqual(decoder.decode(0x1234), (145, 4, 17, 20))

    def test_direct_mapped(self):
        # 4 lines: addresses 0 and 64 both map to line 0
        config = CacheConfig(64, 16, 1)
        self.assertEqual(pattern(config, [0, 4, 16, 64, 0]), "MHMMM")

    def test_two_way(self):
        # same addresses, but now 0 and 64 fit in the same set together
        config = CacheConfig(64, 16, 2)
        self.assertEqual(pattern(config, [0, 4, 16, 64, 0]), "MHMMH")

    def test_lru_and_fifo_differ(self):
        # only 2 lines: load A, B, use A again, load C, use A
        addresses = [0, 16, 0, 32, 0]
        lru = CacheConfig(32, 16, "full", "LRU")
        fifo = CacheConfig(32, 16, "full", "FIFO")
        self.assertEqual(pattern(lru, addresses), "MMHMH")   # B was removed
        self.assertEqual(pattern(fifo, addresses), "MMHMM")  # A was removed

    def test_random_is_repeatable(self):
        config = CacheConfig(64, 16, "full", "RANDOM", seed=7)
        addresses = [(i * 48) % 512 for i in range(200)]
        self.assertEqual(pattern(config, addresses),
                         pattern(config, addresses))

    def test_all_associativities(self):
        for ways in (2, 4, 8):
            config = CacheConfig(1024, 16, ways)
            self.assertEqual(config.num_sets, 64 // ways)
            # "ways" blocks of the same set must all fit together
            step = config.num_sets * config.block_size
            addresses = [i * step for i in range(ways)]
            self.assertEqual(pattern(config, addresses * 2),
                             "M" * ways + "H" * ways)

    def test_invalid_configurations(self):
        for arguments in [(1000, 16, 1), (64, 128, 1),
                          (64, 16, 3), (64, 16, 8)]:
            with self.assertRaises(ValueError):
                CacheConfig(*arguments)

    def test_trace_file_and_statistics(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.txt")
            with open(path, "w") as file:
                file.write("0x1000\n0x1004\n\nW 0x2000\n0x1000\n")
            statistics = SimulatorEngine(CacheConfig(1024, 16, 1)).run_file(path)

        # 0x1000 and 0x2000 share a line in this 1 KB direct-mapped cache
        self.assertEqual(statistics.total_accesses, 4)
        self.assertEqual(statistics.hits, 1)
        self.assertEqual(statistics.misses, 3)
        self.assertAlmostEqual(statistics.hit_rate, 0.25)
        self.assertAlmostEqual(statistics.miss_rate, 0.75)


if __name__ == "__main__":
    unittest.main()
