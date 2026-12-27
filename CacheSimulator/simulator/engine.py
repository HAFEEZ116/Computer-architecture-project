"""Simulator engine: connects the trace, the cache and the statistics."""

from simulator.cache import Cache
from simulator.stats import CacheStatistics


# Trace format: one access per line, for example "R 0x1000" or just "0x1000"
def read_trace(filename):
    """Yield the addresses of a trace file one at a time."""
    with open(filename, "r") as file:
        for line_number, line in enumerate(file, start=1):
            parts = line.split()
            if not parts:
                continue  # skip empty lines
            try:
                yield int(parts[-1], 16)
            except ValueError:
                raise ValueError(
                    f"{filename}, line {line_number}: bad address '{parts[-1]}'")


class SimulatorEngine:
    """Runs one cache configuration.

    A new empty cache is created for every run, so one run
    never affects the next one.
    """

    def __init__(self, config):
        self.config = config

    def run(self, addresses):
        """Simulate a sequence of byte addresses."""
        cache = Cache(self.config)
        statistics = CacheStatistics()
        for address in addresses:
            result = cache.access(address)
            statistics.record(result.hit)
        return statistics

    def run_file(self, trace_file):
        """Simulate a trace file."""
        return self.run(read_trace(trace_file))
