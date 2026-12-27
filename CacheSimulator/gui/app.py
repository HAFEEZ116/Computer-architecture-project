"""View and controller: window, pages and user actions."""
import csv
import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font as tkfont

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from simulator.config import CacheConfig
from gui import charts, model
from gui.widgets import *

PAGES = [("⌂", "Home"), ("⚙", "Configuration"), ("▤", "Workload"), ("≡", "Trace"),
         ("▶", "Simulation"), ("◔", "Results"), ("▥", "Graphs"), ("⇩", "Export"), ("ⓘ", "About")]
COLUMNS = ["Workload", "Size", "Cache", "Accesses", "Hits", "Misses", "Hit %", "Miss %", "Seconds"]

class App(tk.Tk):
    def __init__(self):
        sharpen()                       # must happen before the window exists
        super().__init__()
        self.title("CacheLab - Cache Simulator")
        apply_theme(self)
        width = min(px(1180), self.winfo_screenwidth() - 60)
        height = min(px(740), self.winfo_screenheight() - 100)
        self.geometry(f"{width}x{height}")
        self.minsize(min(px(980), width), min(px(640), height))
        try:
            self.state("zoomed")        # start maximised on Windows
        except tk.TclError:
            pass
        self.trace, self.rows, self.busy, self.messages = None, [], False, queue.Queue()

        side = tk.Frame(self, bg=DARK, width=px(230))
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="◆ CacheLab", bg=DARK, fg=PRIMARY, font=(FONT, 18, "bold")).pack(pady=px(26))
        self.status = tk.Label(self, text="Ready", anchor="w", bg=WHITE, fg=MUTED, padx=16, pady=6)
        self.status.pack(side="bottom", fill="x")
        self.header = tk.Label(self, anchor="w", bg=WHITE, fg=DARK, font=(FONT, 18, "bold"), padx=24, pady=14)
        self.header.pack(fill="x")
        body = tk.Frame(self, bg=BACKGROUND)
        body.pack(fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        self.pages, self.nav = {}, {}
        for icon, name in PAGES:
            item = tk.Label(side, text=f"  {icon}   {name}", anchor="w", bg=DARK, fg=WHITE,
                            padx=px(14), pady=px(10), cursor="hand2", font=(FONT, 11))
            item.pack(fill="x", padx=px(12), pady=px(2))
            item.bind("<Button-1>", lambda e, n=name: self.show(n))
            item.bind("<Enter>", lambda e, w=item: w.config(bg=SIDE_HOVER, fg=WHITE))
            item.bind("<Leave>", lambda e: self.highlight())
            self.nav[name] = item
            page = tk.Frame(body, bg=BACKGROUND, padx=px(32), pady=px(24))
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page
        for _, name in PAGES:
            getattr(self, "build_" + name.lower())(self.pages[name])
        self.show("Home")

    # ---------- helpers ----------
    def show(self, name):
        self.current = name
        self.header.config(text=name)
        self.pages[name].tkraise()
        self.highlight()

    def highlight(self):
        for name, item in self.nav.items():
            active = name == self.current
            item.config(bg=PRIMARY if active else DARK, fg=DARK if active else WHITE)

    def note(self, page, text):
        tk.Label(page, text=text, bg=BACKGROUND, fg=MUTED, justify="left", wraplength=760).pack(anchor="w", pady=8)

    def cards(self, page, titles):
        frame = tk.Frame(page, bg=BACKGROUND)
        frame.pack(fill="x", pady=8)
        cards = []
        for i, title in enumerate(titles):
            card = StatCard(frame, title, accent=ACCENTS[i % len(ACCENTS)])
            card.grid(row=i // 3, column=i % 3, sticky="ew", padx=6, pady=6)
            frame.columnconfigure(i % 3, weight=1)
            cards.append(card)
        return cards

    def choice(self, page, label, values, default, tip):
        row = tk.Frame(page, bg=WHITE, padx=px(20), pady=px(10),
                       highlightthickness=1, highlightbackground=BORDER)
        row.pack(fill="x", pady=px(4))
        tk.Label(row, text=label, bg=WHITE, fg=DARK, width=24, anchor="w",
                 font=(FONT, 11, "bold")).pack(side="left")
        box = ttk.Combobox(row, values=values, width=34, font=(FONT, 11))
        box.set(default)
        box.pack(side="left")
        tooltip(box, tip)
        return box

    # ---------- pages ----------
    def build_home(self, p):
        hero = tk.Frame(p, bg=DARK, padx=px(32), pady=px(28))
        hero.pack(fill="x")
        tk.Label(hero, text="Configurable Cache Simulator", bg=DARK, fg=PRIMARY,
                 font=(FONT, 26, "bold")).pack(anchor="w")
        tk.Label(hero, text="Explore how cache design changes hit and miss rates.", bg=DARK,
                 fg="#F8E4D4", font=(FONT, 12)).pack(anchor="w", pady=(px(6), 0))
        for card, value in zip(self.cards(p, ["Workloads", "Organizations", "Replacement policies"]),
                               [len(model.WORKLOADS), 3, 3]):
            card.set(value)
        self.note(p, "How it works:  1. Configure the cache   2. Choose a workload   "
                     "3. Generate the trace   4. Run the simulation")
        Button(p, "Get started  →", lambda: self.show("Configuration")).pack(anchor="w", pady=px(10))

    def build_configuration(self, p):
        self.capacity = self.choice(p, "Cache capacity (bytes)", [1024, 4096, 16384, 65536], 4096, "Power of two")
        self.block = self.choice(p, "Block size (bytes)", [16, 32, 64, 128], 32, "Power of two")
        self.organization = self.choice(p, "Organization", ["Direct-mapped", "Set-associative", "Fully associative"],
                                        "Set-associative", "How blocks are placed")
        self.ways = self.choice(p, "Associativity (ways)", [2, 4, 8], 4, "Used by set-associative only")
        self.policy = self.choice(p, "Replacement policy", ["LRU", "FIFO", "RANDOM"], "LRU", "Block to remove")
        self.organization.bind("<<ComboboxSelected>>", lambda e: self.ways.config(
            state="normal" if self.organization.get() == "Set-associative" else "disabled"))
        Button(p, "Validate and continue", self.check_config).pack(anchor="w", pady=14)

    def build_workload(self, p):
        names = list(model.WORKLOADS)
        self.workload = self.choice(p, "Workload", names, names[0], "Program to trace")
        self.size = self.choice(p, "Input size", model.WORKLOADS[names[0]][0], 64, "Matrix n or element count")
        def update(e):
            sizes = model.WORKLOADS[self.workload.get()][0]
            self.size.config(values=sizes)
            self.size.set(sizes[0])
        self.workload.bind("<<ComboboxSelected>>", update)
        Button(p, "Continue", lambda: self.show("Trace")).pack(anchor="w", pady=14)

    def build_trace(self, p):
        Button(p, "Generate Trace", self.generate).pack(anchor="w")
        self.trace_bar = ttk.Progressbar(p, mode="indeterminate")
        self.trace_bar.pack(fill="x", pady=14)
        self.trace_info = tk.Label(p, text="No trace yet.", bg=WHITE, anchor="w", justify="left",
                                   padx=16, pady=16, wraplength=760)
        self.trace_info.pack(fill="x")

    def build_simulation(self, p):
        Button(p, "Run Simulation", self.run_simulation).pack(anchor="w")
        self.sim_bar = ttk.Progressbar(p, maximum=100)
        self.sim_bar.pack(fill="x", pady=14)
        self.note(p, "Generate a trace first. Progress is shown in the bar and status line.")

    def build_results(self, p):
        self.result_cards = self.cards(p, ["Total Accesses", "Hits", "Misses", "Hit Rate", "Miss Rate", "Execution Time"])
        frame = tk.Frame(p, bg=WHITE)
        frame.pack(fill="both", expand=True, pady=8)
        self.table = ttk.Treeview(frame, columns=COLUMNS, show="headings", height=5)
        for column in COLUMNS:
            self.table.heading(column, text=column)
            self.table.column(column, stretch=False, anchor="w" if column in ("Workload", "Cache") else "center")
        down = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        across = ttk.Scrollbar(frame, orient="horizontal", command=self.table.xview)
        self.table.config(yscrollcommand=down.set, xscrollcommand=across.set)
        down.pack(side="right", fill="y")
        across.pack(side="bottom", fill="x")
        self.table.pack(fill="both", expand=True)
        self.fit_columns()

    def fit_columns(self):
        """Make every column wide enough for its heading and its longest value."""
        heading, cell = tkfont.Font(font=(FONT, 10, "bold")), tkfont.Font(font=(FONT, 10))
        rows = [self.table.item(item, "values") for item in self.table.get_children()]
        for index, column in enumerate(COLUMNS):
            widths = [heading.measure(column)] + [cell.measure(str(row[index])) for row in rows]
            width = max(widths) + px(28)
            self.table.column(column, width=width, minwidth=width)

    def build_graphs(self, p):
        bar = tk.Frame(p, bg=BACKGROUND)
        bar.pack(fill="x")
        self.graph = ttk.Combobox(bar, values=charts.NAMES, state="readonly")
        self.graph.set("Hit Rate")
        self.graph.pack(side="left", padx=(0, px(12)))
        self.graph.bind("<<ComboboxSelected>>", lambda e: self.draw_graph())
        Button(bar, "Save as PNG", self.save_graph, 140).pack(side="left")
        self.figure = Figure(facecolor=WHITE, dpi=96 * SCALE[0])
        self.canvas = FigureCanvasTkAgg(self.figure, p)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)
        self.draw_graph()

    def build_export(self, p):
        self.note(p, "Save every simulation from this session to a CSV file. "
                     "The full experiment results are in the csv_results folder.")
        Button(p, "Export Results", self.export).pack(anchor="w")

    def build_about(self, p):
        canvas = tk.Canvas(p, bg=BACKGROUND, highlightthickness=0)
        bar = ttk.Scrollbar(p, orient="vertical", command=canvas.yview)
        canvas.config(yscrollcommand=bar.set, yscrollincrement=px(20))
        bar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        content = tk.Frame(canvas, bg=BACKGROUND)
        window = canvas.create_window(0, 0, window=content, anchor="nw")
        texts = []                  # labels whose lines wrap with the window

        def text(parent, value, color=TEXT, size=11, bold=False, pady=2):
            label = tk.Label(parent, text=value, bg=parent["bg"], fg=color, anchor="w", justify="left",
                             font=(FONT, size, "bold" if bold else "normal"))
            label.pack(fill="x", pady=px(pady))
            texts.append(label)

        def section(title):
            card = tk.Frame(content, bg=WHITE, padx=px(20), pady=px(14),
                            highlightthickness=1, highlightbackground=BORDER)
            card.pack(fill="x", padx=(0, px(12)), pady=px(6))
            text(card, title, DARK, 13, True, 4)
            return card

        card = section("About Cache Simulator")
        text(card, "Project Title: Cache Memory Simulator")
        text(card, "Subject: Computer Architecture (CA)")

        card = section("Project Overview")
        text(card, "The Cache Memory Simulator is a software-based project developed to demonstrate the "
                   "working principles of cache memory in computer systems. It helps users understand how "
                   "cache memory improves system performance by reducing memory access time.")
        text(card, "The simulator demonstrates different cache mapping techniques, replacement policies, "
                   "cache hits, cache misses, and overall cache performance through an interactive "
                   "graphical user interface.", pady=6)

        card = section("Project Objectives")
        for item in ["To understand the concept and functionality of cache memory.",
                     "To simulate cache operations and memory access patterns.",
                     "To analyze cache hit and miss ratios.",
                     "To explore different cache replacement policies.",
                     "To understand the impact of cache configuration on system performance."]:
            text(card, "•  " + item)

        card = section("Key Features")
        for item in ["Interactive graphical user interface.", "Cache hit and miss analysis.",
                     "Different cache replacement policies.", "Cache performance statistics.",
                     "Graphical representation of simulation results."]:
            text(card, "•  " + item)

        card = section("Project Information")
        text(card, "Subject: Computer Architecture (CA)")
        text(card, "Group Members:", bold=True, pady=4)
        for member in ["1. Abdul Hafeez (25SP-009-CS)", "2. Areesha Zubair (25SP-027-CS)",
                       "3. Mahnoor Shahid (25SP-031-CS)"]:
            text(card, member)

        card = section("Academic Purpose")
        text(card, "This project is developed as part of the Computer Architecture course to provide "
                   "practical understanding of cache memory organization and its role in improving "
                   "computer system performance.")
        text(card, "Developed By: Group Members", bold=True, pady=4)
        text(card, "Department: Computer Science")

        def resize(event):
            canvas.itemconfigure(window, width=event.width)
            for label in texts:
                label.config(wraplength=max(event.width - px(70), 200))

        def wheel(event):
            if content.winfo_height() > canvas.winfo_height():
                up = event.num == 4 or event.delta > 0
                canvas.yview_scroll(-3 if up else 3, "units")

        def listen(event):
            for name in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                canvas.bind_all(name, wheel)

        def ignore(event):
            for name in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                canvas.unbind_all(name)

        canvas.bind("<Configure>", resize)
        content.bind("<Configure>", lambda e: canvas.config(scrollregion=canvas.bbox("all")))
        canvas.bind("<Enter>", listen)
        canvas.bind("<Leave>", ignore)

    # ---------- actions ----------
    def config_value(self):
        organization = self.organization.get()
        ways = {"Direct-mapped": 1, "Fully associative": "full"}.get(organization) or int(self.ways.get())
        return CacheConfig(int(self.capacity.get()), int(self.block.get()), ways, self.policy.get())

    def check_config(self):
        try:
            self.status.config(text=f"Configuration: {self.config_value()}")
            self.show("Workload")
        except ValueError as error:
            messagebox.showerror("Invalid configuration", str(error))

    def background(self, work, done):
        """Run work() in a thread; only the main thread touches widgets."""
        if self.busy:
            messagebox.showinfo("Please wait", "Another task is still running.")
            return False
        self.busy = True
        def run():
            try:
                self.messages.put(("done", work()))
            except Exception as error:
                self.messages.put(("error", error))
        def poll():
            while not self.messages.empty():
                kind, value = self.messages.get()
                if kind == "progress":
                    self.sim_bar["value"] = value
                    self.status.config(text=f"Simulating... {value:.0f}%")
                    continue
                self.busy = False
                self.trace_bar.stop()
                if kind == "error":
                    messagebox.showerror("Error", str(value))
                else:
                    done(value)
                return
            self.after(100, poll)
        threading.Thread(target=run, daemon=True).start()
        poll()
        return True

    def generate(self):
        name = self.workload.get()
        try:
            size = int(self.size.get())
            if not 2 <= size <= max(model.WORKLOADS[name][0]):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid size", "Choose one of the listed sizes (or a smaller number).")
            return
        def done(result):
            path, count = result
            self.trace = (path, count, name, size)
            self.trace_info.config(text=f"Workload: {name}\nSize: {size}\nAccesses: {count:,}\nSaved to: {path}")
            self.status.config(text="Trace generated")
            messagebox.showinfo("Success", "Trace generated successfully.")
        if self.background(lambda: model.generate_trace(name, size), done):
            self.trace_bar.start(12)
            self.status.config(text="Generating trace...")

    def run_simulation(self):
        if not self.trace:
            messagebox.showerror("No trace", "Generate a trace first.")
            return
        try:
            config = self.config_value()
        except ValueError as error:
            messagebox.showerror("Invalid configuration", str(error))
            return
        path, count, name, size = self.trace
        def done(result):
            s, seconds = result
            values = [f"{s.total_accesses:,}", f"{s.hits:,}", f"{s.misses:,}",
                      f"{s.hit_rate:.2%}", f"{s.miss_rate:.2%}", f"{seconds:.2f} s"]
            for card, value in zip(self.result_cards, values):
                card.set(value)
            row = [name, size, str(config), s.total_accesses, s.hits, s.misses,
                   round(100 * s.hit_rate, 2), round(100 * s.miss_rate, 2), round(seconds, 2)]
            self.rows.append(row)
            self.table.insert("", "end", values=row)
            self.fit_columns()
            self.sim_bar["value"] = 100
            self.status.config(text="Simulation finished")
            self.show("Results")
        self.sim_bar["value"] = 0
        self.background(lambda: model.simulate(config, path, count,
                        lambda percent: self.messages.put(("progress", percent))), done)

    def draw_graph(self):
        charts.draw(self.figure, self.graph.get())
        self.canvas.draw_idle()

    def save_graph(self):
        target = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if target:
            try:
                self.figure.savefig(target, dpi=200)
                messagebox.showinfo("Saved", target)
            except OSError as error:
                messagebox.showerror("Error", str(error))

    def export(self):
        if not self.rows:
            messagebox.showerror("Nothing to export", "Run a simulation first.")
            return
        target = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if target:
            try:
                with open(target, "w", newline="") as file:
                    csv.writer(file).writerows([COLUMNS] + self.rows)
                messagebox.showinfo("Exported", target)
            except OSError as error:
                messagebox.showerror("Error", str(error))
