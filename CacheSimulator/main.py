"""Run one trace with one cache configuration.

Example:
    python main.py traces/array_10000.txt --capacity 4096 --block 32 --ways 4
"""

import argparse

from simulator.config import CacheConfig
from simulator.engine import SimulatorEngine


def ways_value(text):
    return "full" if text.lower() == "full" else int(text)


def main():
    parser = argparse.ArgumentParser(description="Cache simulator")
    parser.add_argument("trace", help="trace file")
    parser.add_argument("--capacity", type=int, default=4096, help="bytes")
    parser.add_argument("--block", type=int, default=32, help="bytes")
    parser.add_argument("--ways", type=ways_value, default=4,
                        help="1, 2, 4, 8 ... or full")
    parser.add_argument("--policy", default="LRU", help="LRU, FIFO or RANDOM")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    try:
        config = CacheConfig(args.capacity, args.block, args.ways,
                             args.policy, args.seed)
        statistics = SimulatorEngine(config).run_file(args.trace)
    except (ValueError, OSError) as error:
        parser.error(str(error))

    print(f"Trace          : {args.trace}")
    print(f"Cache          : {config}")
    print(statistics)


if __name__ == "__main__":
    main()
