"""Bar charts in the terminal, drawn from the CSV files (no extra package)."""
import csv
import os

from cli.model import ROOT

NAMES = ["Hit Rate", "Miss Rate", "Cache Capacity", "Block Size",
         "Associativity", "Replacement Policy"]
WIDTH = 40      # length of a 100% bar


def read_results(name):
    with open(os.path.join(ROOT, "csv_results", name + ".csv")) as file:
        return list(csv.DictReader(file))


def bar(label, fraction):
    filled = round(fraction * WIDTH)
    print(f"  {label:<20} |{'#' * filled:<{WIDTH}}| {100 * fraction:5.1f}%")


def show(choice):
    """Print one chart. Raises OSError if the CSV files are missing."""
    if choice in ("Hit Rate", "Miss Rate"):
        column = "hit_rate" if choice == "Hit Rate" else "miss_rate"
        rows = [r for r in read_results("capacity") if r["capacity"] == "4096"]
        print(f"\n{choice} (4 KB, 32 B blocks, 4-way, LRU)")
        for row in rows:
            bar(row["trace"], float(row[column]))
        return

    if choice == "Replacement Policy":
        rows = [r for r in read_results("replacement") if r["associativity"] == "full"]
        key, title = "policy", "Hit rate by replacement policy (fully associative)"
    else:
        name, key = {"Cache Capacity": ("capacity", "capacity"),
                     "Block Size": ("block_size", "block_size"),
                     "Associativity": ("associativity", "associativity")}[choice]
        rows = read_results(name)
        title = f"Hit rate by {choice.lower()}"

    print(f"\n{title}")
    for trace in dict.fromkeys(r["trace"] for r in rows):
        print(f"\n {trace}")
        for row in rows:
            if row["trace"] == trace:
                bar(row[key], float(row["hit_rate"]))
