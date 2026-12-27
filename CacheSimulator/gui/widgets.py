"""Theme, screen scaling and reusable widgets."""
import tkinter as tk
from tkinter import ttk

# theme: Forest Lilac (dark purple) and Desert Sun (orange)
DARK, PRIMARY, HOVER = "#3A2044", "#EB8F48", "#F2A66B"
WHITE, BACKGROUND, TEXT, MUTED = "#FFFFFF", "#FBF6F1", "#2B1B33", "#75657C"
BORDER, SIDE_HOVER = "#EBDDD1", "#553163"
ACCENTS = ["#3A2044", "#EB8F48", "#2A8C82", "#C0395B", "#7C5BA6", "#8C6239"]
FONT = "Segoe UI"
SCALE = [1.0]


def sharpen():
    """Stop Windows from stretching (and blurring) the window."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (ImportError, AttributeError, OSError):
        pass                    # not Windows


def px(value):
    """Convert a size designed for 100% scaling into real pixels."""
    return int(value * SCALE[0])


def apply_theme(root):
    SCALE[0] = max(1.0, root.winfo_fpixels("1i") / 96)
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(".", font=(FONT, 10), background=WHITE, foreground=TEXT)
    s.configure("TCombobox", padding=px(7), arrowsize=px(16), fieldbackground=WHITE,
                bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
    s.map("TCombobox", fieldbackground=[("disabled", BACKGROUND), ("readonly", WHITE)],
          bordercolor=[("focus", PRIMARY)])
    s.configure("TCombobox", selectbackground=PRIMARY, selectforeground=DARK)
    s.configure("Horizontal.TProgressbar", background=PRIMARY, troughcolor=BORDER, borderwidth=0,
                lightcolor=PRIMARY, darkcolor=PRIMARY, thickness=px(12))
    s.configure("Treeview", rowheight=px(30), borderwidth=0)
    s.configure("Treeview.Heading", font=(FONT, 10, "bold"), background=DARK, foreground=WHITE,
                padding=px(8), borderwidth=0)
    s.map("Treeview.Heading", background=[("active", DARK)])
    s.map("Treeview", background=[("selected", PRIMARY)], foreground=[("selected", DARK)])
    for bar in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
        s.configure(bar, background="#D9C6B8", troughcolor=BACKGROUND, borderwidth=0, arrowsize=px(12),
                    bordercolor=BACKGROUND, lightcolor="#D9C6B8", darkcolor="#D9C6B8", arrowcolor=DARK)
    root.option_add("*TCombobox*Listbox.font", (FONT, 10))


def rounded(canvas, x, y, w, h, r, color):
    points = [x+r, y, x+w-r, y, x+w, y, x+w, y+r, x+w, y+h-r, x+w, y+h, x+w-r, y+h,
              x+r, y+h, x, y+h, x, y+h-r, x, y+r, x, y]
    canvas.create_polygon(points, smooth=True, fill=color, outline="")


class Button(tk.Canvas):
    def __init__(self, parent, text, command, width=200):
        super().__init__(parent, width=px(width), height=px(44), bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.text, self.w = text, px(width)
        self.draw(PRIMARY)
        self.bind("<Enter>", lambda e: self.draw(HOVER))
        self.bind("<Leave>", lambda e: self.draw(PRIMARY))
        self.bind("<Button-1>", lambda e: command())

    def draw(self, color):
        self.delete("all")
        rounded(self, 0, 0, self.w, px(44), px(14), color)
        self.create_text(self.w / 2, px(22), text=self.text, fill=DARK, font=(FONT, 11, "bold"))


class StatCard(tk.Canvas):
    """Rounded card with a soft shadow and a coloured mark."""
    def __init__(self, parent, title, value="-", accent=PRIMARY):
        super().__init__(parent, width=px(170), height=px(108), bg=parent["bg"], highlightthickness=0)
        self.title, self.value, self.accent = title, value, accent
        self.bind("<Configure>", lambda e: self.draw())

    def set(self, value):
        self.value = value
        self.draw()

    def draw(self):
        self.delete("all")
        width = self.winfo_width()
        rounded(self, px(2), px(4), width - px(4), px(102), px(20), BORDER)
        rounded(self, 0, 0, width - px(4), px(102), px(20), WHITE)
        rounded(self, px(18), px(18), px(34), px(6), px(3), self.accent)
        self.create_text(px(18), px(44), anchor="w", text=self.title, fill=MUTED, font=(FONT, 10))
        self.create_text(px(18), px(74), anchor="w", text=self.value, fill=DARK,
                         font=(FONT, 20, "bold"))


def tooltip(widget, text):
    tip = []
    def show(e):
        window = tk.Toplevel(widget)
        window.wm_overrideredirect(True)
        window.geometry(f"+{e.x_root + 12}+{e.y_root + 12}")
        tk.Label(window, text=text, bg=DARK, fg=WHITE, padx=8, pady=4, font=(FONT, 9)).pack()
        tip.append(window)
    def hide(e):
        while tip:
            tip.pop().destroy()
    widget.bind("<Enter>", show, add="+")
    widget.bind("<Leave>", hide, add="+")
