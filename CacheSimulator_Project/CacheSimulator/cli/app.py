"""Menu-driven command line interface."""
import csv

from simulator.config import CacheConfig
from cli import model, text_charts

COLUMNS = ["Workload", "Size", "Cache", "Accesses", "Hits", "Misses", "Hit %", "Miss %", "Seconds"]

ABOUT = """
Project Title: Cache Memory Simulator
Subject: Computer Architecture (CA)

Project Overview
  The Cache Memory Simulator is a software-based project developed to demonstrate
  the working principles of cache memory in computer systems. It shows different
  cache mapping techniques, replacement policies, cache hits, cache misses and
  overall cache performance through an interactive command line interface.

Project Objectives
  - To understand the concept and functionality of cache memory.
  - To simulate cache operations and memory access patterns.
  - To analyze cache hit and miss ratios.
  - To explore different cache replacement policies.
  - To understand the impact of cache configuration on system performance.

Key Features
  - Interactive menu-based command line interface.
  - Cache hit and miss analysis.
  - Different cache replacement policies.
  - Cache performance statistics.
  - Graphical representation of simulation results.

Group Members
  1. Abdul Hafeez    (25SP-009-CS)
  2. Areesha Zubair  (25SP-027-CS)
  3. Mahnoor Shahid  (25SP-031-CS)

Department: Computer Science
This project is developed as part of the Computer Architecture course."""


def pick(title, options, default=None):
    """Show a numbered list and return the chosen item. Enter keeps the default."""
    print(f"\n{title}")
    for number, option in enumerate(options, 1):
        mark = "  (current)" if option == default else ""
        print(f"  {number}. {option}{mark}")
    while True:
        text = input("Choice: ").strip()
        if not text and default is not None:
            return default
        if text.isdecimal() and 1 <= int(text) <= len(options):
            return options[int(text) - 1]
        print(f"Please enter a number from 1 to {len(options)}.")


def ask_number(title, default):
    """Ask for a whole number. Enter keeps the default."""
    while True:
        text = input(f"{title} [{default}]: ").strip()
        if not text:
            return default
        if text.isdecimal():
            return int(text)
        print("Please enter a whole number.")


class App:
    def __init__(self):
        self.config = CacheConfig(4096, 32, 4, "LRU")
        self.workload = next(iter(model.WORKLOADS))
        self.size = model.WORKLOADS[self.workload][0][0]
        self.trace = None       # (path, accesses, workload, size)
        self.rows = []          # one row per simulation of this session

    def run(self):
        actions = [("Configure cache", self.configure),
                   ("Choose workload", self.choose_workload),
                   ("Generate trace", self.generate),
                   ("Run simulation", self.simulate),
                   ("Show results", self.results),
                   ("Graphs", self.graphs),
                   ("Export results to CSV", self.export),
                   ("About", lambda: print(ABOUT)),
                   ("Exit", None)]
        labels = [label for label, _ in actions]
        print("=" * 60)
        print("  CacheLab - Configurable Cache Simulator")
        print("=" * 60)
        while True:
            trace = (f"{self.trace[2]}, size {self.trace[3]} ({self.trace[1]:,} accesses)"
                     if self.trace else "not generated")
            print(f"\nCache    : {self.config}")
            print(f"Workload : {self.workload}, size {self.size}")
            print(f"Trace    : {trace}")
            action = dict(actions)[pick("Main menu", labels)]
            if action is None:
                return
            try:
                action()
            except (ValueError, OSError) as error:
                print(f"\nError: {error}")

    def configure(self):
        old = self.config
        capacity = ask_number("\nCache capacity in bytes (power of two)", old.capacity)
        block = ask_number("Block size in bytes (power of two)", old.block_size)
        kinds = ["Direct-mapped", "Set-associative", "Fully associative"]
        current = kinds[0] if old.ways == 1 else kinds[2] if old.is_fully_associative else kinds[1]
        kind = pick("Organization", kinds, current)
        if kind == "Direct-mapped":
            ways = 1
        elif kind == "Fully associative":
            ways = "full"
        else:
            ways = ask_number("Associativity (ways)", old.ways if current == kinds[1] else 4)
        policy = pick("Replacement policy", ["LRU", "FIFO", "RANDOM"], old.policy)
        # raises ValueError if invalid, and then the old setup is kept
        self.config = CacheConfig(capacity, block, ways, policy)
        print(f"\nConfiguration saved: {self.config}")

    def choose_workload(self):
        name = pick("Workload", list(model.WORKLOADS), self.workload)
        sizes = model.WORKLOADS[name][0]
        current = self.size if name == self.workload else sizes[0]
        print(f"\nListed sizes: {sizes[0]} or {sizes[1]} (a smaller number also works)")
        size = ask_number("Input size", current)
        if not 2 <= size <= max(sizes):
            raise ValueError(f"Size must be from 2 to {max(sizes)}")
        if (name, size) != (self.workload, self.size):
            self.trace = None       # the old trace belongs to another choice
        self.workload, self.size = name, size

    def generate(self):
        print("\nGenerating trace...", flush=True)
        path, count = model.generate_trace(self.workload, self.size)
        self.trace = (path, count, self.workload, self.size)
        print(f"Trace generated: {count:,} accesses\nSaved to: {path}")

    def simulate(self):
        if not self.trace:
            self.generate()
        path, count, name, size = self.trace

        def progress(percent):
            print(f"\rSimulating... {percent:3.0f}%", end="", flush=True)

        progress(0)
        stats, seconds = model.simulate(self.config, path, count, progress)
        progress(100)
        self.rows.append([name, size, str(self.config), stats.total_accesses, stats.hits,
                          stats.misses, round(100 * stats.hit_rate, 2),
                          round(100 * stats.miss_rate, 2), round(seconds, 2)])
        print(f"\n\n{stats}\nExecution time : {seconds:.2f} s")

    def results(self):
        if not self.rows:
            print("\nNo results yet. Run a simulation first.")
            return
        table = [COLUMNS] + [[str(value) for value in row] for row in self.rows]
        widths = [max(len(row[i]) for row in table) for i in range(len(COLUMNS))]
        line = "-+-".join("-" * width for width in widths)
        print()
        for number, row in enumerate(table):
            print(" | ".join(value.ljust(width) for value, width in zip(row, widths)))
            if number == 0:
                print(line)

    def graphs(self):
        choice = pick("Graphs", text_charts.NAMES + ["Back"])
        if choice == "Back":
            return
        try:
            text_charts.show(choice)
        except FileNotFoundError:
            print("\nRun the experiments first (see README).")
            return
        path = input("\nSave as PNG? Type a file name, or press Enter to skip: ").strip()
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            from cli import charts
            charts.save_png(choice, path)
        except ImportError:
            print("PNG graphs need matplotlib: pip install -r requirements.txt")
            return
        print(f"Saved: {path}")

    def export(self):
        if not self.rows:
            print("\nNothing to export. Run a simulation first.")
            return
        path = input("\nCSV file name [results.csv]: ").strip() or "results.csv"
        with open(path, "w", newline="") as file:
            csv.writer(file).writerows([COLUMNS] + self.rows)
        print(f"Exported: {path}")


def main():
    try:
        App().run()
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")
