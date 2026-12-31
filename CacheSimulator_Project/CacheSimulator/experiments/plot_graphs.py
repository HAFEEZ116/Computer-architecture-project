"""Draws the graphs from the CSV files.

Run from the project folder:  python -m experiments.plot_graphs
"""

import csv
import os

import matplotlib
matplotlib.use("Agg")          # save to files, no window needed
import matplotlib.pyplot as plt

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_FOLDER = os.path.join(PROJECT_FOLDER, "csv_results")
GRAPH_FOLDER = os.path.join(PROJECT_FOLDER, "graphs")

GROUPS = [("Matrix multiplication", "matrix"),
          ("Array and linked list", ("array", "linkedlist")),
          ("Sorting", ("mergesort", "quicksort"))]


def load(name):
    with open(os.path.join(CSV_FOLDER, name + ".csv")) as file:
        return list(csv.DictReader(file))


def percent(row, column):
    return float(row[column]) * 100


def trace_names(rows):
    return list(dict.fromkeys(row["trace"] for row in rows))


def save(figure, filename):
    figure.tight_layout()
    figure.savefig(os.path.join(GRAPH_FOLDER, filename), dpi=150)
    plt.close(figure)


def baseline_bars(column, title, filename):
    """One bar per trace for the baseline cache."""
    rows = [r for r in load("capacity") if r["capacity"] == "4096"]
    figure, axis = plt.subplots(figsize=(10, 5))
    bars = axis.bar([r["trace"] for r in rows],
                    [percent(r, column) for r in rows])
    axis.bar_label(bars, fmt="%.1f")
    axis.set_title(f"{title} (4 KB, 32 B blocks, 4-way, LRU)")
    axis.set_ylabel(f"{title.split()[0]} rate (%)")
    axis.set_ylim(0, 110)
    axis.tick_params(axis="x", rotation=30)
    save(figure, filename)


def line_graph(experiment, column, labels, title, x_label, filename):
    """Hit rate against one setting, one panel per workload pair."""
    rows = load(experiment)
    figure, axes = plt.subplots(len(GROUPS), 1, figsize=(8, 10), sharex=True)

    for axis, (group_title, prefix) in zip(axes, GROUPS):
        names = [n for n in trace_names(rows) if n.startswith(prefix)]
        for number, name in enumerate(names):
            values = [percent(r, "hit_rate") for r in rows
                      if r["trace"] == name]
            # different styles so that lines on top of each other stay visible
            axis.plot(list(labels), values, label=name,
                      marker="osD^"[number], linestyle=["-", "--"][number % 2],
                      markersize=10 - 2 * number)
        axis.set_title(group_title)
        axis.set_xlabel(x_label)
        axis.tick_params(labelbottom=True)
        axis.set_ylim(35, 105)
        axis.grid(alpha=0.3)
        axis.legend()

    for axis in axes:
        axis.set_ylabel(column)
    figure.suptitle(title)
    save(figure, filename)


def replacement_graph():
    """LRU, FIFO and Random for 4-way and fully associative caches."""
    rows = load("replacement")
    names = trace_names(rows)
    figure, axes = plt.subplots(2, 1, figsize=(11, 8))
    for axis, ways, label in zip(axes, ["4", "full"],
                                 ["4-way", "Fully associative"]):
        for number, policy in enumerate(["LRU", "FIFO", "RANDOM"]):
            values = [percent(r, "hit_rate") for r in rows
                      if r["associativity"] == ways and r["policy"] == policy]
            positions = [x + (number - 1) * 0.27 for x in range(len(names))]
            axis.bar(positions, values, width=0.27, label=policy)
        axis.set_title(f"Replacement policies: {label} (4 KB, 32 B blocks)")
        axis.set_xticks(range(len(names)), names, rotation=20)
        axis.set_ylabel("Hit rate (%)")
        axis.set_ylim(0, 120)
        axis.legend(ncol=3, loc="upper left")
    save(figure, "replacement_policy_comparison.png")


def main():
    os.makedirs(GRAPH_FOLDER, exist_ok=True)
    baseline_bars("hit_rate", "Hit rate comparison", "hit_rate_comparison.png")
    baseline_bars("miss_rate", "Miss rate comparison",
                  "miss_rate_comparison.png")
    line_graph("capacity", "Hit rate (%)",
               ["1 KB", "4 KB", "16 KB", "64 KB"],
               "Effect of cache capacity (32 B, 4-way, LRU)",
               "Capacity", "cache_capacity_comparison.png")
    line_graph("block_size", "Hit rate (%)",
               ["16 B", "32 B", "64 B", "128 B"],
               "Effect of block size (4 KB, 4-way, LRU)",
               "Block size", "block_size_comparison.png")
    line_graph("associativity", "Hit rate (%)",
               ["1", "2", "4", "8", "full"],
               "Effect of associativity (4 KB, 32 B, LRU)",
               "Ways", "associativity_comparison.png")
    replacement_graph()
    print("Graphs saved in", GRAPH_FOLDER)


if __name__ == "__main__":
    main()
