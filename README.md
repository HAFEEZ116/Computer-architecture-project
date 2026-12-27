# Configurable Cache Simulator

Computer Architecture assignment: a cache simulator in Python, with workloads, traces,
experiments, graphs and a report.

## Features
- Direct-mapped, set-associative (2, 4, 8-way and others) and fully associative
- LRU, FIFO and Random replacement
- Configurable capacity, block size and associativity
- Reports accesses, hits, misses, hit rate and miss rate

## Requirements
Python 3.8 or newer. Only the graphs need an extra package:

    pip install -r requirements.txt

## How to reproduce everything
All project files are in the [CacheSimulator](CacheSimulator) folder. Run all commands from that folder.

| Step | Command | Output |
|---|---|---|
| 1. Test | `python -m unittest discover tests -v` | 10 tests, `OK` |
| 2. Traces | `python -m workloads.generate_traces` | 12 traces in `traces/` |
| 3. Experiments | `python -m experiments.run_experiments` | 4 CSV files in `csv_results/` |
| 4. Graphs | `python -m experiments.plot_graphs` | 6 PNG files in `graphs/` |

Step 2 needs roughly 170 MB of disk space. Step 3 takes several minutes.

## Run one configuration

    python -m workloads.generate_traces
    python main.py traces/array_10000.txt --capacity 4096 --block 32 --ways 4 --policy LRU

Expected: 30000 accesses, 26250 hits, 3750 misses, hit rate 0.8750.

| Option | Meaning | Default |
|---|---|---|
| `--capacity` | cache size in bytes (power of two) | 4096 |
| `--block` | block size in bytes (power of two) | 32 |
| `--ways` | 1 (direct-mapped), 2, 4, 8 ... or `full` | 4 |
| `--policy` | LRU, FIFO or RANDOM | LRU |
| `--seed` | seed for Random | 42 |

## Folders

| Folder | Contents |
|---|---|
| `simulator/` | cache simulator |
| `workloads/` | matrix multiplication, array/linked list, sorting, trace generator |
| `experiments/` | experiment runner and graph script |
| `traces/` | generated traces, `samples/`, `trace_info.csv` |
| `csv_results/` | raw results (`hit_rate` and `miss_rate` are fractions) |
| `graphs/` | PNG graphs |
| `report/` | technical report |
| `tests/` | unit tests |

## How it works
A workload runs and writes one line per memory access (`R 0x400000`).
The simulator reads that file, splits each address into tag, index and
offset, checks the selected set and counts hits and misses.

## Assumptions
Addresses are simulated. Writes load the block on a miss, like reads.
Full traces are not stored in Git; step 2 recreates them exactly.

## Graphical interface

    pip install -r requirements.txt
    python run_gui.py

Uses Tkinter (included with Python on Windows) and matplotlib.
The Graphs page draws its charts from the CSV files in csv_results.
