"""Runs every workload and saves its trace in the traces folder.

Run from the project folder:  python -m workloads.generate_traces
"""

import csv
import os
from itertools import islice

from workloads import array_linkedlist as al
from workloads import matrix_multiply as mm
from workloads import sorting
from workloads.trace_recorder import TraceRecorder

MATRIX_SIZES = [64, 128]
LIST_SIZES = [10000, 50000]
SORT_SIZES = [10000, 20000]
PASSES = 3            # traversals are repeated to show temporal locality
SEED_A, SEED_B, SEED_VALUES, SEED_LAYOUT, SEED_SORT = 1, 2, 3, 4, 5
SAMPLE_LINES = 20

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE_FOLDER = os.path.join(PROJECT_FOLDER, "traces")
SAMPLE_FOLDER = os.path.join(TRACE_FOLDER, "samples")


def save_trace(name, parameters, run_workload, info):
    """Run one workload, save its trace and a short sample of it."""
    path = os.path.join(TRACE_FOLDER, name + ".txt")
    with TraceRecorder(path) as recorder:
        result = run_workload(recorder)

    with open(path) as trace, \
            open(os.path.join(SAMPLE_FOLDER, name + "_sample.txt"), "w") as out:
        out.writelines(islice(trace, SAMPLE_LINES))

    info.append([name, parameters, recorder.count])
    print(f"{name:20} {recorder.count:>10} accesses")
    return result


def main():
    os.makedirs(SAMPLE_FOLDER, exist_ok=True)
    info = []

    for n in MATRIX_SIZES:
        a = mm.make_matrix(n, SEED_A)
        b = mm.make_matrix(n, SEED_B)
        text = f"n={n}, seeds={SEED_A},{SEED_B}"
        c1 = save_trace(f"matrix_ijk_{n}", text,
                        lambda r: mm.multiply_ijk(a, b, r), info)
        c2 = save_trace(f"matrix_ikj_{n}", text,
                        lambda r: mm.multiply_ikj(a, b, r), info)
        assert c1 == c2, "loop orders gave different results"

    for size in LIST_SIZES:
        values = al.make_values(size, SEED_VALUES)
        head = al.build_linked_list(values, SEED_LAYOUT)
        text = f"size={size}, passes={PASSES}, seed={SEED_VALUES}"
        s1 = save_trace(f"array_{size}", text,
                        lambda r: al.traverse_array(values, PASSES, r), info)
        s2 = save_trace(f"linkedlist_{size}",
                        f"{text}, layout seed={SEED_LAYOUT}",
                        lambda r: al.traverse_linked_list(head, PASSES, r), info)
        assert s1 == s2, "array and list gave different sums"

    for size in SORT_SIZES:
        data = sorting.make_data(size, SEED_SORT)   # both sorts get this data
        text = f"size={size}, seed={SEED_SORT}"
        r1 = save_trace(f"mergesort_{size}", text,
                        lambda r: sorting.merge_sort(data, r), info)
        r2 = save_trace(f"quicksort_{size}", text,
                        lambda r: sorting.quick_sort(data, r), info)
        assert r1 == r2 == sorted(data), "sorting went wrong"

    with open(os.path.join(TRACE_FOLDER, "trace_info.csv"), "w",
              newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["trace", "parameters", "accesses"])
        writer.writerows(info)


if __name__ == "__main__":
    main()
