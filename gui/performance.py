import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import threading
import queue

from services.benchmark import BenchmarkService


class PerformanceWindow(tk.Toplevel):
    """Graphical interface for algorithm performance evaluation."""

    BG = "#f1f5f9"
    WHITE = "#ffffff"
    TEXT = "#0f172a"
    MUTED = "#64748b"

    COLOURS = {
        "Bubble Sort": "#dc2626",
        "Insertion Sort": "#d97706",
        "Merge Sort": "#2563eb",
        "Linear Search": "#dc2626",
        "Binary Search": "#2563eb",
        "Hash Search": "#059669"
    }

    def __init__(self, parent):
        """Initialise the performance benchmarking window."""

        super().__init__(parent)

        self.title("ContactHub | Algorithm Performance Lab")
        self.geometry("1100x800")
        self.minsize(900, 700)
        self.configure(bg=self.BG)

        self.benchmark = BenchmarkService()
        self.results = []

        # Queue safely transfers results from the worker thread
        self.result_queue = queue.Queue()

        self.experiment_var = tk.StringVar(value="Sorting")
        self.scenario_var = tk.StringVar(value="random")
        self.metric_var = tk.StringVar(value="Execution Time")
        self.status_var = tk.StringVar(value="Ready")

        self.create_widgets()

    def create_widgets(self):
        """Create experiment controls, chart and results table."""

        container = tk.Frame(
            self,
            bg=self.BG,
            padx=25,
            pady=20
        )

        container.pack(fill="both", expand=True)

        tk.Label(
            container,
            text="Algorithm Performance Lab",
            font=("Segoe UI", 24, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w")

        tk.Label(
            container,
            text="Evaluate algorithm efficiency using synthetic datasets.",
            font=("Segoe UI", 10),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w", pady=(3, 18))

        # Experiment configuration panel
        controls = tk.Frame(
            container,
            bg=self.WHITE,
            padx=15,
            pady=15
        )

        controls.pack(fill="x", pady=(0, 15))

        tk.Label(
            controls,
            text="Experiment",
            bg=self.WHITE
        ).pack(side="left", padx=5)

        experiment_box = ttk.Combobox(
            controls,
            textvariable=self.experiment_var,
            values=["Sorting", "Searching"],
            state="readonly",
            width=12
        )

        experiment_box.pack(side="left", padx=5)

        experiment_box.bind(
            "<<ComboboxSelected>>",
            self.update_scenarios
        )

        tk.Label(
            controls,
            text="Scenario",
            bg=self.WHITE
        ).pack(side="left", padx=5)

        self.scenario_box = ttk.Combobox(
            controls,
            textvariable=self.scenario_var,
            values=["random", "sorted", "reverse"],
            state="readonly",
            width=12
        )

        self.scenario_box.pack(side="left", padx=5)

        self.run_button = ttk.Button(
            controls,
            text="Run Benchmark",
            style="Primary.TButton",
            command=self.run_benchmark
        )

        self.run_button.pack(side="left", padx=10)

        self.export_button = ttk.Button(
            controls,
            text="Export CSV",
            command=self.export_results,
            state="disabled"
        )

        self.export_button.pack(side="right")

        # Chart configuration panel
        chart_panel = tk.Frame(
            container,
            bg=self.WHITE,
            padx=15,
            pady=12
        )

        chart_panel.pack(fill="both", expand=True)

        chart_header = tk.Frame(
            chart_panel,
            bg=self.WHITE
        )

        chart_header.pack(fill="x")

        tk.Label(
            chart_header,
            text="Performance Comparison",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        metric_box = ttk.Combobox(
            chart_header,
            textvariable=self.metric_var,
            values=["Execution Time", "Comparisons"],
            state="readonly",
            width=17
        )

        metric_box.pack(side="right")

        metric_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.draw_chart()
        )

        # Canvas used for drawing charts without external libraries
        self.canvas = tk.Canvas(
            chart_panel,
            bg=self.WHITE,
            height=260,
            highlightthickness=0
        )

        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind(
            "<Configure>",
            lambda event: self.draw_chart()
        )

        # Results table
        table_panel = tk.Frame(
            container,
            bg=self.WHITE,
            padx=12,
            pady=12
        )

        table_panel.pack(
            fill="both",
            pady=(15, 0)
        )

        tk.Label(
            table_panel,
            text="Experimental Results",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))

        table_frame = tk.Frame(
            table_panel,
            bg=self.WHITE
        )

        table_frame.pack(fill="both", expand=True)

        columns = (
            "algorithm",
            "size",
            "scenario",
            "time",
            "comparisons",
            "preparation"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=6
        )

        headings = [
            ("algorithm", "Algorithm", 160),
            ("size", "Dataset Size", 100),
            ("scenario", "Scenario", 100),
            ("time", "Time (ms)", 120),
            ("comparisons", "Comparisons", 120),
            ("preparation", "Preparation (ms)", 140)
        ]

        for column, title, width in headings:

            self.table.heading(column, text=title)

            self.table.column(
                column,
                width=width,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Status and progress indicators
        self.progress = ttk.Progressbar(
            container,
            mode="indeterminate"
        )

        self.progress.pack(
            fill="x",
            pady=(12, 5)
        )

        tk.Label(
            container,
            textvariable=self.status_var,
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w")

    def update_scenarios(self, event=None):
        """Update available scenarios for the experiment type."""

        if self.experiment_var.get() == "Sorting":

            self.scenario_box.configure(
                values=["random", "sorted", "reverse"]
            )

            self.scenario_var.set("random")

        else:

            self.scenario_box.configure(
                values=["first", "middle", "last", "missing"]
            )

            self.scenario_var.set("last")

    def run_benchmark(self):
        """Start benchmarking without blocking the interface."""

        experiment = self.experiment_var.get()
        scenario = self.scenario_var.get()

        self.run_button.configure(state="disabled")
        self.export_button.configure(state="disabled")

        self.status_var.set(
            "Running experiments. Please wait..."
        )

        self.progress.start(10)

        # Execute computationally expensive work in a worker thread
        worker = threading.Thread(
            target=self.execute_benchmark,
            args=(experiment, scenario),
            daemon=True
        )

        worker.start()

        # Periodically check whether the worker has completed
        self.after(100, self.check_results)

    def execute_benchmark(self, experiment, scenario):
        """Execute experiments in the background worker thread."""

        try:

            if experiment == "Sorting":

                results = self.benchmark.benchmark_sorting(
                    scenario=scenario
                )

            else:

                results = self.benchmark.benchmark_searching(
                    scenario=scenario
                )

            self.result_queue.put(("success", results))

        except Exception as error:

            self.result_queue.put(("error", str(error)))

    def check_results(self):
        """Process worker results on the main Tkinter thread."""

        try:

            status, data = self.result_queue.get_nowait()

        except queue.Empty:

            self.after(100, self.check_results)
            return

        self.progress.stop()

        self.run_button.configure(state="normal")

        if status == "error":

            self.status_var.set("Benchmark failed.")

            messagebox.showerror(
                "Benchmark Error",
                data,
                parent=self
            )

            return

        self.results = data

        self.populate_table()
        self.draw_chart()

        self.export_button.configure(state="normal")

        self.status_var.set(
            f"Completed {len(self.results)} benchmark experiments."
        )

    def populate_table(self):
        """Display benchmark results in the results table."""

        for item in self.table.get_children():

            self.table.delete(item)

        for result in self.results:

            self.table.insert(
                "",
                "end",
                values=(
                    result["algorithm"],
                    result["dataset_size"],
                    result["scenario"],
                    f"{result['execution_time_ms']:.6f}",
                    result["comparisons"],
                    f"{result['preparation_time_ms']:.6f}"
                )
            )

    def draw_chart(self):
        """Draw a line chart of the selected performance metric."""

        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 100:
            return

        if not self.results:

            self.canvas.create_text(
                width / 2,
                height / 2,
                text="Run a benchmark to visualise results.",
                fill=self.MUTED,
                font=("Segoe UI", 12)
            )

            return

        # Select the metric to display
        metric = (
            "execution_time_ms"
            if self.metric_var.get() == "Execution Time"
            else "comparisons"
        )

        sizes = sorted({
            result["dataset_size"]
            for result in self.results
        })

        algorithms = list(dict.fromkeys(
            result["algorithm"]
            for result in self.results
        ))

        maximum = max(
            result[metric]
            for result in self.results
        )

        maximum = maximum * 1.1 if maximum > 0 else 1

        left = 85
        right = width - 35
        top = 20
        bottom = height - 65

        chart_width = right - left
        chart_height = bottom - top

        # Draw horizontal grid lines and numerical axis labels
        for index in range(5):

            fraction = index / 4

            y = bottom - fraction * chart_height
            value = maximum * fraction

            self.canvas.create_line(
                left,
                y,
                right,
                y,
                fill="#e2e8f0"
            )

            self.canvas.create_text(
                left - 10,
                y,
                text=f"{value:,.2f}",
                anchor="e",
                fill=self.MUTED,
                font=("Segoe UI", 9)
            )

        # Draw chart axes
        self.canvas.create_line(
            left, top, left, bottom,
            fill="#94a3b8"
        )

        self.canvas.create_line(
            left, bottom, right, bottom,
            fill="#94a3b8"
        )

        # Assign equally spaced positions to dataset sizes
        positions = {}

        for index, size in enumerate(sizes):

            x = left + (
                index / max(1, len(sizes) - 1)
            ) * chart_width

            positions[size] = x

            self.canvas.create_text(
                x,
                bottom + 15,
                text=f"{size:,}",
                fill=self.MUTED,
                font=("Segoe UI", 9)
            )

        # Draw a separate line for every algorithm
        for algorithm in algorithms:

            records = sorted(
                [
                    result
                    for result in self.results
                    if result["algorithm"] == algorithm
                ],
                key=lambda result: result["dataset_size"]
            )

            colour = self.COLOURS.get(
                algorithm,
                "#334155"
            )

            points = []

            for result in records:

                x = positions[result["dataset_size"]]

                y = bottom - (
                    result[metric] / maximum
                ) * chart_height

                points.extend([x, y])

                self.canvas.create_oval(
                    x - 4,
                    y - 4,
                    x + 4,
                    y + 4,
                    fill=colour,
                    outline=colour
                )

            if len(points) >= 4:

                self.canvas.create_line(
                    *points,
                    fill=colour,
                    width=2
                )

        # Draw the chart legend
        legend_x = left

        for algorithm in algorithms:

            colour = self.COLOURS.get(
                algorithm,
                "#334155"
            )

            self.canvas.create_rectangle(
                legend_x,
                height - 20,
                legend_x + 12,
                height - 8,
                fill=colour,
                outline=""
            )

            self.canvas.create_text(
                legend_x + 18,
                height - 14,
                text=algorithm,
                anchor="w",
                font=("Segoe UI", 9),
                fill=self.TEXT
            )

            legend_x += 155

    def export_results(self):
        """Export completed experiments to a selected CSV file."""

        if not self.results:

            messagebox.showwarning(
                "No Results",
                "Run a benchmark before exporting.",
                parent=self
            )

            return

        file_path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".csv",
            initialfile="benchmark_results.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not file_path:
            return

        try:

            self.benchmark.export_results(
                self.results,
                file_path
            )

            messagebox.showinfo(
                "Export Successful",
                "Benchmark results exported successfully.",
                parent=self
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Export Failed",
                str(error),
                parent=self
            )