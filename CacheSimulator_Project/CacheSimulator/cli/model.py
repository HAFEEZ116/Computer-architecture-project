"""Model: connects the CLI to the workloads and the simulator (no printing here)."""
import os
import time

from simulator.cache import Cache
from simulator.stats import CacheStatistics
from simulator.engine import read_trace
from workloads import array_linkedlist as al, matrix_multiply as mm, sorting, search
from workloads.trace_recorder import TraceRecorder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _matrix(function):
    return lambda n, r: function(mm.make_matrix(n, 1), mm.make_matrix(n, 2), r)


# name -> (allowed sizes, function(size, recorder))
WORKLOADS = {
    "Matrix Multiplication (ijk)": ((64, 128), _matrix(mm.multiply_ijk)),
    "Matrix Multiplication (ikj)": ((64, 128), _matrix(mm.multiply_ikj)),
    "Array Traversal": ((10000, 50000), lambda n, r: al.traverse_array(al.make_values(n, 3), 3, r)),
    "Linked List Traversal": ((10000, 50000), lambda n, r: al.traverse_linked_list(
        al.build_linked_list(al.make_values(n, 3), 4), 3, r)),
    "Merge Sort": ((10000, 20000), lambda n, r: sorting.merge_sort(sorting.make_data(n, 5), r)),
    "Quick Sort": ((10000, 20000), lambda n, r: sorting.quick_sort(sorting.make_data(n, 5), r)),
    "Linear Search": ((1000, 5000), lambda n, r: search.search(n, r, False)),
    "Binary Search": ((1000, 5000), lambda n, r: search.search(n, r, True)),
}


def generate_trace(name, size):
    slug = name.lower().replace(" ", "_").replace("(", "").replace(")", "")
    path = os.path.join(ROOT, "traces", f"cli_{slug}_{size}.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with TraceRecorder(path) as recorder:
        WORKLOADS[name][1](size, recorder)
    return path, recorder.count


def simulate(config, path, total, progress):
    """Run one simulation; progress(percent) is called now and then."""
    start = time.perf_counter()
    cache, stats = Cache(config), CacheStatistics()
    for number, address in enumerate(read_trace(path), 1):
        stats.record(cache.access(address).hit)
        if number % 20000 == 0:
            progress(100 * number / total)
    return stats, time.perf_counter() - start
