"""
PT 101 - Platform Technologies: Final Project
Topic 3: Page Replacement Simulator (FIFO, LRU, Optimal) - Graphical User Interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Tuple


# ==============================================================================
# CORE SIMULATION ALGORITHMS (FIFO, LRU, OPTIMAL)
# ==============================================================================

def simulate_fifo(pages: List[int], capacity: int) -> Dict:
    """Simulates First-In, First-Out (FIFO) Page Replacement."""
    frames: List[int] = []
    pointer = 0
    trace = []
    hits = 0
    faults = 0

    for page in pages:
        if page in frames:
            status = "HIT"
            hits += 1
            replaced = "-"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < capacity:
                frames.append(page)
                replaced = "None (Empty Slot)"
            else:
                replaced = str(frames[pointer])
                frames[pointer] = page
                pointer = (pointer + 1) % capacity

        snapshot = [str(f) for f in frames] + ["-"] * (capacity - len(frames))
        trace.append((page, snapshot, status, replaced))

    return _build_results("FIFO (First-In, First-Out)", pages, capacity, frames, trace, hits, faults)


def simulate_lru(pages: List[int], capacity: int) -> Dict:
    """Simulates Least Recently Used (LRU) Page Replacement."""
    frames: List[int] = []
    last_used: Dict[int, int] = {}
    trace = []
    hits = 0
    faults = 0

    for i, page in enumerate(pages):
        if page in frames:
            status = "HIT"
            hits += 1
            replaced = "-"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < capacity:
                frames.append(page)
                replaced = "None (Empty Slot)"
            else:
                lru_page = min(frames, key=lambda p: last_used[p])
                lru_index = frames.index(lru_page)
                replaced = str(lru_page)
                frames[lru_index] = page

        last_used[page] = i
        snapshot = [str(f) for f in frames] + ["-"] * (capacity - len(frames))
        trace.append((page, snapshot, status, replaced))

    return _build_results("LRU (Least Recently Used)", pages, capacity, frames, trace, hits, faults)


def simulate_optimal(pages: List[int], capacity: int) -> Dict:
    """Simulates Optimal Page Replacement (OPT)."""
    frames: List[int] = []
    trace = []
    hits = 0
    faults = 0

    for i, page in enumerate(pages):
        if page in frames:
            status = "HIT"
            hits += 1
            replaced = "-"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < capacity:
                frames.append(page)
                replaced = "None (Empty Slot)"
            else:
                farthest_use = -1
                victim_page = frames[0]

                for f_page in frames:
                    try:
                        next_use = pages[i + 1:].index(f_page)
                    except ValueError:
                        victim_page = f_page
                        break

                    if next_use > farthest_use:
                        farthest_use = next_use
                        victim_page = f_page

                victim_index = frames.index(victim_page)
                replaced = str(victim_page)
                frames[victim_index] = page

        snapshot = [str(f) for f in frames] + ["-"] * (capacity - len(frames))
        trace.append((page, snapshot, status, replaced))

    return _build_results("Optimal (OPT)", pages, capacity, frames, trace, hits, faults)


def _build_results(
    name: str,
    pages: List[int],
    capacity: int,
    final_frames: List[int],
    trace: List[Tuple[int, List[str], str, str]],
    hits: int,
    faults: int,
) -> Dict:
    """Packages simulation output into a clean dictionary."""
    total = len(pages)
    hit_ratio = (hits / total) * 100 if total > 0 else 0.0
    fault_ratio = (faults / total) * 100 if total > 0 else 0.0

    return {
        "name": name,
        "capacity": capacity,
        "total_refs": total,
        "trace": trace,
        "final_frames": [str(f) for f in final_frames] + ["-"] * (capacity - len(final_frames)),
        "hits": hits,
        "faults": faults,
        "hit_ratio": hit_ratio,
        "fault_ratio": fault_ratio,
    }


# ==============================================================================
# GRAPHICAL USER INTERFACE (TKINTER)
# ==============================================================================

class PageReplacementApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("PT 101 | Page Replacement Simulator (FIFO • LRU • Optimal)")
        self.geometry("1020x700")
        self.minsize(860, 580)

        # Color Palette (Modern Slate & Indigo Theme)
        self.colors = {
            "bg": "#F1F5F9",          # Light slate background
            "card": "#FFFFFF",        # White card surface
            "header": "#1E293B",      # Dark slate header
            "primary": "#2563EB",     # Vibrant blue accent
            "primary_hover": "#1D4ED8",
            "secondary": "#E2E8F0",
            "text": "#0F172A",
            "muted": "#64748B",
            "hit_bg": "#DCFCE7",      # Soft green for HIT rows
            "hit_fg": "#166534",
            "fault_bg": "#FEE2E2",    # Soft red for FAULT rows
            "fault_fg": "#991B1B",
            "border": "#CBD5E1",
        }

        self.configure(bg=self.colors["bg"])
        self._setup_styles()
        self._build_layout()

        # Pre-load Test Case 1 for immediate usability
        self.ref_var.set("7 0 1 2 0 3 0 4 2 3 0 3 2")
        self.frames_var.set("3")
        self.run_simulation()

    def _setup_styles(self):
        """Configures ttk widget styles for a modern, clean look."""
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Card.TFrame", background=self.colors["card"], relief="flat")

        style.configure(
            "Title.TLabel",
            background=self.colors["header"],
            foreground="#FFFFFF",
            font=("Segoe UI", 15, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.colors["header"],
            foreground="#CBD5E1",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Section.TLabel",
            background=self.colors["card"],
            foreground=self.colors["text"],
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background=self.colors["card"],
            foreground=self.colors["muted"],
            font=("Segoe UI", 9),
        )

        # Primary Action Button
        style.configure(
            "Primary.TButton",
            background=self.colors["primary"],
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 7),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", self.colors["primary_hover"])],
        )

        # Secondary Action Button
        style.configure(
            "Secondary.TButton",
            background=self.colors["secondary"],
            foreground=self.colors["text"],
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#CBD5E1")],
        )

        # Notebook Tabs
        style.configure("TNotebook", background=self.colors["bg"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 7),
            background=self.colors["secondary"],
            foreground=self.colors["text"],
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.colors["card"])],
            foreground=[("selected", self.colors["primary"])],
        )

        # Treeview Table
        style.configure(
            "Treeview",
            font=("Consolas", 10),
            rowheight=28,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E2E8F0",
            foreground=self.colors["text"],
            padding=(6, 6),
        )

    def _build_layout(self):
        """Builds the responsive UI grid."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        # 1. TOP BANNER HEADER
        header_frame = tk.Frame(self, bg=self.colors["header"], padx=20, pady=14)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.columnconfigure(0, weight=1)

        ttk.Label(
            header_frame,
            text="PAGE REPLACEMENT SIMULATOR",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header_frame,
            text="PT 101 - Platform Technologies | FIFO • Least Recently Used (LRU) • Optimal (OPT)",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        # 2. INPUT & CONTROLS CARD
        input_card = ttk.Frame(self, style="Card.TFrame", padding=16)
        input_card.grid(row=1, column=0, sticky="ew", padx=16, pady=(14, 8))
        input_card.columnconfigure(0, weight=3)
        input_card.columnconfigure(1, weight=1)
        input_card.columnconfigure(2, weight=2)

        # Page Reference String Input
        ttk.Label(input_card, text="Page-Reference String (space or comma separated):", style="Section.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 12)
        )
        self.ref_var = tk.StringVar()
        ref_entry = ttk.Entry(input_card, textvariable=self.ref_var, font=("Consolas", 11))
        ref_entry.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(4, 10))
        ref_entry.bind("<Return>", lambda e: self.run_simulation())

        # Frame Count Input
        ttk.Label(input_card, text="Page Frames (1 - 20):", style="Section.TLabel").grid(
            row=0, column=1, sticky="w", padx=(0, 12)
        )
        self.frames_var = tk.StringVar(value="3")
        frames_spin = ttk.Spinbox(
            input_card, from_=1, to=20, textvariable=self.frames_var, font=("Consolas", 11), width=8
        )
        frames_spin.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(4, 10))
        frames_spin.bind("<Return>", lambda e: self.run_simulation())

        # Algorithm Selector
        ttk.Label(input_card, text="Select Algorithm:", style="Section.TLabel").grid(
            row=0, column=2, sticky="w"
        )
        self.algo_var = tk.StringVar(value="FIFO")
        algo_frame = ttk.Frame(input_card, style="Card.TFrame")
        algo_frame.grid(row=1, column=2, sticky="ew", pady=(4, 10))

        for idx, algo in enumerate(["FIFO", "LRU", "Optimal"]):
            rb = tk.Radiobutton(
                algo_frame,
                text=algo,
                variable=self.algo_var,
                value=algo,
                command=self.run_simulation,
                bg=self.colors["card"],
                fg=self.colors["text"],
                activebackground=self.colors["card"],
                selectcolor="#DBEAFE",
                font=("Segoe UI", 10, "bold"),
                cursor="hand2",
            )
            rb.grid(row=0, column=idx, padx=(0, 12))

        # Bottom Row of Input Card: Action Buttons + Quick Test Case Presets
        btn_row = ttk.Frame(input_card, style="Card.TFrame")
        btn_row.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(2, 0))
        btn_row.columnconfigure(3, weight=1)

        ttk.Button(
            btn_row, text="▶ Run Simulation", style="Primary.TButton", command=self.run_simulation, cursor="hand2"
        ).grid(row=0, column=0, padx=(0, 8))

        ttk.Button(
            btn_row, text="📊 Compare All", style="Secondary.TButton", command=self.show_comparison_tab, cursor="hand2"
        ).grid(row=0, column=1, padx=(0, 8))

        ttk.Button(
            btn_row, text="Clear", style="Secondary.TButton", command=self.clear_all, cursor="hand2"
        ).grid(row=0, column=2, padx=(0, 16))

        # Preset Dropdown for Quick Demo Testing
        preset_frame = ttk.Frame(btn_row, style="Card.TFrame")
        preset_frame.grid(row=0, column=3, sticky="e")
        ttk.Label(preset_frame, text="Load Test Case:", style="Body.TLabel").pack(side="left", padx=(0, 6))

        self.presets = {
            "TC1: Standard (3 Frames)": ("7 0 1 2 0 3 0 4 2 3 0 3 2", "3"),
            "TC2: All Unique / Worst Case (4 Frames)": ("1 2 3 4 5 6", "4"),
            "TC3: High Locality / Unfilled (3 Frames)": ("4 5 4 5 4 5 4 5", "3"),
            "TC4: Belady's Anomaly (4 Frames)": ("1 2 3 4 1 2 5 1 2 3 4 5", "4"),
            "TC5: Single Frame Boundary (1 Frame)": ("2 2 5 3 3 2", "1"),
        }
        self.preset_var = tk.StringVar(value="TC1: Standard (3 Frames)")
        preset_menu = ttk.Combobox(
            preset_frame,
            textvariable=self.preset_var,
            values=list(self.presets.keys()),
            state="readonly",
            width=34,
            font=("Segoe UI", 9),
        )
        preset_menu.pack(side="left")
        preset_menu.bind("<<ComboboxSelected>>", self._apply_preset)

        # 3. KPI METRICS BAR
        kpi_frame = ttk.Frame(self)
        kpi_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        for i in range(5):
            kpi_frame.columnconfigure(i, weight=1)

        self.kpi_refs = self._create_kpi_card(kpi_frame, 0, "TOTAL REFERENCES", "0", self.colors["text"])
        self.kpi_hits = self._create_kpi_card(kpi_frame, 1, "PAGE HITS", "0 (0.00%)", self.colors["hit_fg"])
        self.kpi_faults = self._create_kpi_card(kpi_frame, 2, "PAGE FAULTS", "0 (0.00%)", self.colors["fault_fg"])
        self.kpi_final = self._create_kpi_card(kpi_frame, 3, "FINAL FRAMES", "[ - ]", self.colors["primary"])
        self.kpi_algo = self._create_kpi_card(kpi_frame, 4, "ACTIVE ALGORITHM", "FIFO", self.colors["text"])

        # 4. OUTPUT NOTEBOOK (TRACE TABLE & COMPARISON SUMMARY)
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 14))

        # Tab 1: Frame-by-Frame Trace
        self.trace_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=10)
        self.trace_tab.columnconfigure(0, weight=1)
        self.trace_tab.rowconfigure(0, weight=1)
        self.notebook.add(self.trace_tab, text="  Frame-by-Frame Trace  ")

        self.trace_tree = ttk.Treeview(self.trace_tab, show="headings")
        trace_scroll_y = ttk.Scrollbar(self.trace_tab, orient="vertical", command=self.trace_tree.yview)
        trace_scroll_x = ttk.Scrollbar(self.trace_tab, orient="horizontal", command=self.trace_tree.xview)
        self.trace_tree.configure(yscrollcommand=trace_scroll_y.set, xscrollcommand=trace_scroll_x.set)

        self.trace_tree.grid(row=0, column=0, sticky="nsew")
        trace_scroll_y.grid(row=0, column=1, sticky="ns")
        trace_scroll_x.grid(row=1, column=0, sticky="ew")

        # Row Color Tags
        self.trace_tree.tag_configure("HIT", background=self.colors["hit_bg"], foreground=self.colors["hit_fg"])
        self.trace_tree.tag_configure("FAULT", background=self.colors["fault_bg"], foreground=self.colors["fault_fg"])

        # Tab 2: Algorithm Comparison Summary
        self.compare_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=14)
        self.compare_tab.columnconfigure(0, weight=1)
        self.compare_tab.rowconfigure(1, weight=1)
        self.notebook.add(self.compare_tab, text="  Algorithm Comparison Summary  ")

        self.compare_banner = ttk.Label(
            self.compare_tab,
            text="Side-by-Side Comparison Across FIFO, LRU, and Optimal",
            style="Section.TLabel",
        )
        self.compare_banner.grid(row=0, column=0, sticky="w", pady=(0, 10))

        comp_cols = ("Algorithm", "Total Refs", "Hits", "Faults", "Hit Ratio", "Fault Ratio", "Final Frames")
        self.compare_tree = ttk.Treeview(self.compare_tab, columns=comp_cols, show="headings", height=6)
        for col in comp_cols:
            self.compare_tree.heading(col, text=col)
            width = 210 if col == "Algorithm" else 130
            self.compare_tree.column(col, width=width, anchor="center")

        self.compare_tree.tag_configure("BEST", background=self.colors["hit_bg"], foreground=self.colors["hit_fg"])
        self.compare_tree.grid(row=1, column=0, sticky="nsew")

    def _create_kpi_card(self, parent, col: int, title: str, default_val: str, val_color: str) -> tk.Label:
        """Creates a clean summary metric card."""
        card = tk.Frame(parent, bg=self.colors["card"], padx=12, pady=10, highlightbackground=self.colors["border"], highlightthickness=1)
        pad_right = 0 if col == 4 else 8
        card.grid(row=0, column=col, sticky="ew", padx=(0, pad_right))

        tk.Label(
            card, text=title, bg=self.colors["card"], fg=self.colors["muted"], font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        val_label = tk.Label(
            card, text=default_val, bg=self.colors["card"], fg=val_color, font=("Segoe UI", 12, "bold")
        )
        val_label.pack(anchor="w", pady=(2, 0))
        return val_label

    def _apply_preset(self, _event=None):
        """Loads a selected test case preset into the input fields and runs it."""
        selected = self.preset_var.get()
        if selected in self.presets:
            refs, frames = self.presets[selected]
            self.ref_var.set(refs)
            self.frames_var.set(frames)
            self.run_simulation()

    def _parse_inputs(self) -> Tuple[List[int], int]:
        """Validates user inputs and returns (pages_list, frame_capacity)."""
        raw_refs = self.ref_var.get().strip()
        if not raw_refs:
            raise ValueError("Please enter a page-reference string.")

        tokens = raw_refs.replace(",", " ").split()
        try:
            pages = [int(x) for x in tokens]
        except ValueError:
            raise ValueError("Page-reference string must contain only valid integers separated by spaces or commas.")

        if any(p < 0 for p in pages):
            raise ValueError("Page numbers must be non-negative integers (0 or greater).")

        try:
            capacity = int(self.frames_var.get().strip())
        except ValueError:
            raise ValueError("Number of page frames must be a valid integer.")

        if capacity < 1 or capacity > 50:
            raise ValueError("Number of page frames must be between 1 and 50.")

        return pages, capacity

    def run_simulation(self):
        """Runs the simulation and updates both the trace table and comparison summary."""
        try:
            pages, capacity = self._parse_inputs()
        except ValueError as err:
            messagebox.showerror("Invalid Input", str(err))
            return

        # Run all 3 so comparison tab is always up to date
        results = {
            "FIFO": simulate_fifo(pages, capacity),
            "LRU": simulate_lru(pages, capacity),
            "Optimal": simulate_optimal(pages, capacity),
        }

        selected_algo = self.algo_var.get()
        active_res = results[selected_algo]

        # Update KPI Cards
        self.kpi_refs.config(text=str(active_res["total_refs"]))
        self.kpi_hits.config(text=f"{active_res['hits']} ({active_res['hit_ratio']:.2f}%)")
        self.kpi_faults.config(text=f"{active_res['faults']} ({active_res['fault_ratio']:.2f}%)")
        self.kpi_final.config(text=f"[ {' | '.join(active_res['final_frames'])} ]")
        self.kpi_algo.config(text=selected_algo)

        # Populate Frame-by-Frame Trace Table
        self._populate_trace_table(active_res)

        # Populate Comparison Summary Table
        self._populate_comparison_table(list(results.values()))

    def _populate_trace_table(self, res: Dict):
        """Dynamically rebuilds columns for N frames and inserts trace rows."""
        self.trace_tree.delete(*self.trace_tree.get_children())

        capacity = res["capacity"]
        frame_cols = [f"Frame {i + 1}" for i in range(capacity)]
        columns = ["Step", "Page Ref"] + frame_cols + ["Status", "Replaced Page"]

        self.trace_tree["columns"] = columns
        for col in columns:
            self.trace_tree.heading(col, text=col)
            if col in ("Step", "Page Ref", "Status"):
                self.trace_tree.column(col, width=90, anchor="center")
            elif col == "Replaced Page":
                self.trace_tree.column(col, width=160, anchor="center")
            else:
                self.trace_tree.column(col, width=85, anchor="center")

        for step, (page, snapshot, status, replaced) in enumerate(res["trace"], start=1):
            row_values = [step, page] + snapshot + [status, replaced]
            self.trace_tree.insert("", "end", values=row_values, tags=(status,))

    def _populate_comparison_table(self, all_results: List[Dict]):
        """Populates the side-by-side comparison table and highlights lowest fault count."""
        self.compare_tree.delete(*self.compare_tree.get_children())
        min_faults = min(r["faults"] for r in all_results)

        for r in all_results:
            tag = ("BEST",) if r["faults"] == min_faults else ()
            self.compare_tree.insert(
                "",
                "end",
                values=(
                    r["name"],
                    r["total_refs"],
                    r["hits"],
                    r["faults"],
                    f"{r['hit_ratio']:.2f}%",
                    f"{r['fault_ratio']:.2f}%",
                    f"[ {' | '.join(r['final_frames'])} ]",
                ),
                tags=tag,
            )

    def show_comparison_tab(self):
        """Runs simulation and switches directly to the Comparison Summary tab."""
        self.run_simulation()
        self.notebook.select(self.compare_tab)

    def clear_all(self):
        """Clears inputs and resets tables."""
        self.ref_var.set("")
        self.frames_var.set("3")
        self.trace_tree.delete(*self.trace_tree.get_children())
        self.compare_tree.delete(*self.compare_tree.get_children())
        self.kpi_refs.config(text="0")
        self.kpi_hits.config(text="0 (0.00%)")
        self.kpi_faults.config(text="0 (0.00%)")
        self.kpi_final.config(text="[ - ]")


if __name__ == "__main__":
    app = PageReplacementApp()
    app.mainloop()