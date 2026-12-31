"""Draws the PNG charts of the Graphs menu from the CSV files (needs matplotlib)."""
import csv
import os

from matplotlib.transforms import ScaledTranslation

from cli.model import ROOT

DARK, PRIMARY = "#3A2044", "#EB8F48"
ACCENTS = ["#3A2044", "#EB8F48", "#2A8C82", "#C0395B", "#7C5BA6", "#8C6239"]

NAMES = ["Hit Rate", "Miss Rate", "Cache Capacity", "Block Size",
         "Associativity", "Replacement Policy"]
GROUPS = [("Matrix", "matrix"), ("Array / List", ("array", "linkedlist")),
          ("Sorting", ("mergesort", "quicksort"))]


def read_results(name):
    with open(os.path.join(ROOT, "csv_results", name + ".csv")) as file:
        return list(csv.DictReader(file))


def short(value):
    """Turn 4096 into 4K for the axis labels."""
    return f"{int(value) // 1024}K" if value.isdigit() and int(value) >= 1024 else value


def tidy(axis):
    axis.spines[["top", "right"]].set_visible(False)


def baseline_chart(figure, choice):
    """One bar per trace for the baseline cache."""
    column = "hit_rate" if choice == "Hit Rate" else "miss_rate"
    rows = [r for r in read_results("capacity") if r["capacity"] == "4096"]
    axis = figure.add_subplot()
    bars = axis.barh([r["trace"] for r in rows], [100 * float(r[column]) for r in rows],
                     color=PRIMARY if choice == "Hit Rate" else DARK)
    axis.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
    axis.invert_yaxis()
    axis.set_xlim(0, 110)
    axis.set_xlabel(choice + " (%)")
    tidy(axis)


def policy_chart(figure):
    """LRU, FIFO and Random in a fully associative cache."""
    rows = [r for r in read_results("replacement") if r["associativity"] == "full"]
    names = list(dict.fromkeys(r["trace"] for r in rows))
    axis = figure.add_subplot()
    for number, policy in enumerate(["LRU", "FIFO", "RANDOM"]):
        values = [100 * float(r["hit_rate"]) for r in rows if r["policy"] == policy]
        axis.barh([y + (number - 1) * 0.27 for y in range(len(names))], values,
                  height=0.27, label=policy, color=ACCENTS[number])
    axis.set_yticks(range(len(names)), names)
    axis.invert_yaxis()
    axis.set_xlabel("Hit rate (%), fully associative")
    axis.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    tidy(axis)


def line_chart(figure, choice):
    """Hit rate against one setting, one panel per workload pair."""
    key = {"Cache Capacity": "capacity", "Block Size": "block_size",
           "Associativity": "associativity"}[choice]
    rows = read_results(key)
    axes = figure.subplots(1, 3, sharey=True)
    for axis, (title, prefix) in zip(axes, GROUPS):
        names = [n for n in dict.fromkeys(r["trace"] for r in rows) if n.startswith(prefix)]
        for number, name in enumerate(names):
            points = [r for r in rows if r["trace"] == name]
            axis.plot([short(r[key]) for r in points],
                      [100 * float(r["hit_rate"]) for r in points], marker="o", label=name,
                      color=ACCENTS[number], linestyle="-" if number % 2 == 0 else "--")
        axis.set_title(title, fontsize=10)
        axis.set_xlabel(choice)
        axis.grid(alpha=0.25)
        # place the legend a fixed distance (in points) under the axis, so that
        # it never covers the axis title, whatever the window size or scaling
        below = axis.transAxes + ScaledTranslation(0, -38 / 72, figure.dpi_scale_trans)
        axis.legend(loc="upper center", bbox_to_anchor=(0.5, 0), bbox_transform=below,
                    frameon=False, fontsize=8)
        tidy(axis)
    axes[0].set_ylabel("Hit rate (%)")


def draw(figure, choice):
    """Draw one chart. Raises OSError if the CSV files are missing."""
    figure.clear()
    if choice in ("Hit Rate", "Miss Rate"):
        baseline_chart(figure, choice)
    elif choice == "Replacement Policy":
        policy_chart(figure)
    else:
        line_chart(figure, choice)
    figure.suptitle(choice + " comparison", color=DARK, fontweight="bold")
    figure.set_layout_engine("tight")


def save_png(choice, path):
    from matplotlib.figure import Figure
    figure = Figure(figsize=(11, 6), facecolor="white")
    draw(figure, choice)
    figure.savefig(path, dpi=200)
