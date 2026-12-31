"""Runs all cache experiments and saves the results as CSV files.

Run from the project folder:  python -m experiments.run_experiments

One setting is changed at a time, starting from the baseline
4 KB, 32 B blocks, 4-way, LRU.
"""

import csv
import os
from multiprocessing import Pool

from simulator.config import CacheConfig
from simulator.engine import SimulatorEngine
from simulator.engine import read_trace

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE_FOLDER = os.path.join(PROJECT_FOLDER, "traces")
CSV_FOLDER = os.path.join(PROJECT_FOLDER, "csv_results")

BASELINE = {"capacity": 4096, "block_size": 32, "associativity": 4,
            "policy": "LRU"}
CAPACITIES = [1024, 4096, 16384, 65536]
BLOCK_SIZES = [16, 32, 64, 128]
ASSOCIATIVITIES = [1, 2, 4, 8, "full"]
POLICIES = ["LRU", "FIFO", "RANDOM"]
SEED = 42

COLUMNS = ["trace", "capacity", "block_size", "associativity", "policy",
           "seed", "total_accesses", "hits", "misses", "hit_rate",
           "miss_rate"]


def experiment_settings():
    """Return {experiment name: list of configurations}."""
    def change(**values):
        return {**BASELINE, **values}

    return {
        "capacity": [change(capacity=c) for c in CAPACITIES],
        "block_size": [change(block_size=b) for b in BLOCK_SIZES],
        "associativity": [change(associativity=a) for a in ASSOCIATIVITIES],
        # policies matter more with more ways, so try several associativities
        "replacement": [change(associativity=a, policy=p)
                        for a in (2, 4, 8, "full") for p in POLICIES],
    }


def run_trace(name):
    """Run every configuration on one trace."""
    addresses = list(read_trace(os.path.join(TRACE_FOLDER, name + ".txt")))
    finished = {}      # the baseline appears in several experiments
    results = {}

    for experiment, settings in experiment_settings().items():
        results[experiment] = []
        for setting in settings:
            key = tuple(setting.values())
            if key not in finished:
                config = CacheConfig(seed=SEED, **setting)
                s = SimulatorEngine(config).run(addresses)
                finished[key] = [s.total_accesses, s.hits, s.misses,
                                 f"{s.hit_rate:.6f}", f"{s.miss_rate:.6f}"]
            results[experiment].append([name, *key, SEED, *finished[key]])

    print(f"finished {name}", flush=True)
    return results


def main():
    with open(os.path.join(TRACE_FOLDER, "trace_info.csv")) as file:
        names = [row["trace"] for row in csv.DictReader(file)]

    os.makedirs(CSV_FOLDER, exist_ok=True)
    with Pool() as pool:
        all_results = pool.map(run_trace, names)   # keeps the trace order

    for experiment in experiment_settings():
        path = os.path.join(CSV_FOLDER, experiment + ".csv")
        with open(path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(COLUMNS)
            for results in all_results:
                writer.writerows(results[experiment])


if __name__ == "__main__":
    main()
