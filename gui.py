"""
gui.py
Tkinter graphical interface for the I/O Peripheral Controller Simulator.
"""

import tkinter as tk
from tkinter import ttk, messagebox

try:
    from .simulation import IOSimulator
except ImportError:
    from simulation import IOSimulator


class SimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("I/O Interface and Peripheral Controller Simulator")
        self.root.geometry("920x680")
        self.root.minsize(760, 560)

        self.simulator = IOSimulator()
        self._build_ui()
        self._refresh_state()
        self._append_trace("Ready. Enter data and press Start Transfer.")

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer,
            text="I/O Interface and Peripheral Controller Simulator",
            font=("Arial", 17, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            outer,
            text="CPU ↔ Status Register / Data Register ↔ Simulated Printer",
            font=("Arial", 10),
        ).pack(anchor="w", pady=(3, 12))

        controls = ttk.LabelFrame(outer, text="Transfer controls", padding=10)
        controls.pack(fill="x", pady=(0, 10))

        ttk.Label(controls, text="Data to send:").grid(row=0, column=0, sticky="w")
        self.data_entry = ttk.Entry(controls, width=38)
        self.data_entry.grid(row=0, column=1, padx=8, sticky="ew")
        self.data_entry.insert(0, "HELLO")

        ttk.Label(controls, text="Initial busy cycles:").grid(
            row=0, column=2, padx=(12, 4), sticky="e"
        )
        self.busy_var = tk.IntVar(value=2)
        ttk.Spinbox(
            controls, from_=0, to=10, width=5, textvariable=self.busy_var
        ).grid(row=0, column=3, sticky="w")

        controls.columnconfigure(1, weight=1)

        buttons = ttk.Frame(controls)
        buttons.grid(row=1, column=0, columnspan=4, sticky="w", pady=(10, 0))
        ttk.Button(buttons, text="Start Transfer", command=self.start).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(buttons, text="Next Step", command=self.next_step).pack(
            side="left", padx=6
        )
        ttk.Button(buttons, text="Run All", command=self.run_all).pack(
            side="left", padx=6
        )
        ttk.Button(buttons, text="Reset", command=self.reset).pack(
            side="left", padx=6
        )

        state = ttk.LabelFrame(outer, text="Register and device state", padding=10)
        state.pack(fill="x", pady=(0, 10))

        self.status_value = tk.StringVar()
        self.data_value = tk.StringVar()
        self.phase_value = tk.StringVar()
        self.poll_value = tk.StringVar()
        self.received_value = tk.StringVar()

        fields = [
            ("STATUS register:", self.status_value),
            ("DATA register:", self.data_value),
            ("Simulation phase:", self.phase_value),
            ("Polling checks:", self.poll_value),
            ("Printer output:", self.received_value),
        ]
        for row, (label, variable) in enumerate(fields):
            ttk.Label(state, text=label, font=("Arial", 10, "bold")).grid(
                row=row, column=0, sticky="w", pady=3
            )
            ttk.Label(state, textvariable=variable).grid(
                row=row, column=1, sticky="w", padx=10, pady=3
            )
        state.columnconfigure(1, weight=1)

        trace_frame = ttk.LabelFrame(outer, text="Timing trace / execution log", padding=8)
        trace_frame.pack(fill="both", expand=True)

        self.trace_box = tk.Text(trace_frame, height=15, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(
            trace_frame, orient="vertical", command=self.trace_box.yview
        )
        self.trace_box.configure(yscrollcommand=scrollbar.set)
        self.trace_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        ttk.Label(
            outer,
            text="Polling: CPU repeatedly checks STATUS. Handshake: peripheral acknowledges the data.",
            foreground="#555555",
        ).pack(anchor="w", pady=(8, 0))

    def _append_trace(self, message):
        self.trace_box.configure(state="normal")
        self.trace_box.insert("end", message + "\n")
        self.trace_box.see("end")
        self.trace_box.configure(state="disabled")

    def _sync_trace(self, old_length):
        for line in self.simulator.trace[old_length:]:
            self._append_trace(line)

    def _refresh_state(self):
        state = self.simulator.get_state()
        self.status_value.set(state["status"])
        self.data_value.set(state["data"])
        self.phase_value.set(state["phase"])
        self.poll_value.set(str(state["poll_count"]))
        self.received_value.set(", ".join(state["received"]) or "(nothing received yet)")

    def start(self):
        try:
            old_length = len(self.simulator.trace)
            self.simulator.start_transfer(
                self.data_entry.get(), busy_cycles=self.busy_var.get()
            )
            self._sync_trace(old_length)
            self._refresh_state()
        except (ValueError, RuntimeError) as error:
            messagebox.showwarning("Cannot start transfer", str(error))

    def next_step(self):
        old_length = len(self.simulator.trace)
        message = self.simulator.step()
        self._sync_trace(old_length)
        if len(self.simulator.trace) == old_length:
            self._append_trace(message)
        self._refresh_state()

    def run_all(self):
        if self.simulator.phase == "IDLE":
            self.start()
            if self.simulator.phase == "IDLE":
                return
        old_length = len(self.simulator.trace)
        self.simulator.run_to_completion()
        self._sync_trace(old_length)
        self._refresh_state()

    def reset(self):
        self.simulator.reset()
        self.trace_box.configure(state="normal")
        self.trace_box.delete("1.0", "end")
        self.trace_box.configure(state="disabled")
        self._sync_trace(0)
        self._refresh_state()


def launch_gui():
    root = tk.Tk()
    SimulatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
