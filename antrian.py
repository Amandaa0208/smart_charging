import tkinter as tk
from tkinter import ttk, messagebox
import itertools
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import datetime as dt
import matplotlib.dates as mdates
import random


class SmartChargingApp:
    def __init__(self, root):
        """Initialize the Smart Charging Simulator application."""
        self.root = root
        self.root.title("Smart Charging Simulator")
        try:
            self.root.state("zoomed")
        except Exception:
            self.root.geometry("1600x900")
        self.root.configure(bg="black")

        # Initialize application data
        self.queue = []
        self.served = []
        self.unique_ids = []
        self.counter = itertools.count(1)
        self.cs_status = [None] * 15
        self.cs_uid = [None] * 15
        self.cs_timer = [0] * 15
        self.cs_running = [False] * 15
        self.cs_energies = [0.0] * 15
        self.voltage = 216
        self.cs_capacities = [200.0] * 15
        self.cs_currents = [(cap * 1000) / self.voltage for cap in self.cs_capacities]
        self.power_threshold = 3000.0
        self.charging_duration = 600  # seconds

        # Data contoh
        self.cs_data = [
            200.194, 199.188, 199.584, 199.98, 199.98, 200.376, 200.376, 200.376, 201.388, 201.786,
            200.772, 200.772, 200.736, 200.772, 200.772, 200.772, 200.772, 201.168, 201.168, 201.168,
            201.168, 201.168, 201.168, 201.564, 201.564, 200.546, 200.546, 200.94, 200.94, 190.366,
            190.366, 183.24, 183.24, 183.24, 169.672, 169.672, 170.006, 161.544, 161.544, 161.544,
            161.544, 152.4, 148.044, 148.044, 148.044, 147.32, 143.988, 138.918, 138.918, 130.806,
            128.778, 126.75, 126.75, 122.694, 126.75, 108.284, 104.236, 102.212, 102.212, 95.95,
            88.88, 88.88, 86.86, 86.02, 86.02, 85.176, 83.312, 83.64
        ]
        self.cs_index = [0] * 15

        self.setup_ui()
        self.update_timers()
        self.update_load_graph()

    def setup_ui(self):
        """Set up the user interface for the application."""
        # Header
        header = tk.Label(
            self.root,
            text="SMART CHARGING SIMULATOR",
            font=("Arial", 18, "bold"),
            bg="black",
            fg="#FFFF00"
        )
        header.grid(row=0, column=0, columnspan=2, pady=5)

        # Sidebar Left
        sidebar = tk.Frame(self.root, padx=5, pady=5, bg="black")
        sidebar.grid(row=1, column=0, rowspan=2, sticky="ns")

        btn_number = tk.Button(sidebar, text="Take Number", command=self.take_number,
                               bg="black", fg="#00FF00", font=("Arial", 9))
        btn_number.pack(fill="x", pady=3)

        btn_call = tk.Button(sidebar, text="Call", command=self.call_number,
                             bg="black", fg="#00FF00", font=("Arial", 9))
        btn_call.pack(fill="x", pady=3)

        tk.Label(sidebar, text="Queue List", font=("Arial", 9, "bold"),
                 bg="black", fg="#FFFF00").pack()
        self.list_queue = tk.Listbox(sidebar, height=8, bg="black", fg="#FFFFFF")
        self.list_queue.pack(fill="both", expand=True, pady=3)

        tk.Label(sidebar, text="Active Unique IDs", font=("Arial", 9, "bold"),
                 bg="black", fg="#FFFF00").pack()
        self.list_unique = tk.Listbox(sidebar, height=4, bg="black", fg="#FFFFFF")
        self.list_unique.pack(fill="both", expand=True, pady=3)

        tk.Label(sidebar, text="Served", font=("Arial", 9, "bold"),
                 bg="black", fg="#FFFF00").pack()
        self.list_served = tk.Listbox(sidebar, height=6, bg="black", fg="#FFFFFF")
        self.list_served.pack(fill="both", expand=True, pady=3)

        # Top Panel (Graphs)
        top_panel = tk.Frame(self.root, bg="black")
        top_panel.grid(row=1, column=1, sticky="nsew")
        self.root.grid_columnconfigure(1, weight=1)

        top_panel.grid_columnconfigure(0, weight=1)
        top_panel.grid_columnconfigure(1, weight=2)

        # Load Graph (Left)
        frame_load = tk.LabelFrame(top_panel, text="Load Graph", bg="black", fg="yellow")
        frame_load.grid(row=0, column=0, padx=3, pady=3, sticky="nsew")
        fig_load = Figure(figsize=(3.5, 2.5), facecolor="black")
        ax_load = fig_load.add_subplot(111)
        ax_load.set_facecolor("black")
        ax_load.tick_params(colors="white", labelsize=8)
        ax_load.set_title("Real-Time Power Graph", color="yellow", fontsize=10)
        ax_load.set_xlabel("Time", color="white", fontsize=8)
        ax_load.set_ylabel("Power (kW)", color="white", fontsize=8)
        ax_load.set_ylim(0, 4500)
        ax_load.grid(True, linestyle=":", linewidth=0.7, color="gray")
        ax_load.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

        line_beban, = ax_load.plot([], [], "b-",linewidth=2, label="Other Load")
        line_kontrak, = ax_load.plot([], [], "g--",linewidth=2, label="Contract Power")
        line_tersedia, = ax_load.plot([], [], "y-", linewidth=2,label="Available Power")

        ax_load.legend(loc="upper right", facecolor="black", edgecolor="white",
                       labelcolor="white", fontsize=8)

        canvas_load = FigureCanvasTkAgg(fig_load, master=frame_load)
        canvas_load.get_tk_widget().pack(fill="both", expand=True)

        self.load_graph = {
            "ax": ax_load,
            "canvas": canvas_load,
            "x": [],
            "beban": [],
            "kontrak": [],
            "tersedia": [],
            "line_beban": line_beban,
            "line_kontrak": line_kontrak,
            "line_tersedia": line_tersedia,
        }

        # Total Graph (Right)
        frame_total = tk.LabelFrame(top_panel, text="Total Power Graph", bg="black", fg="yellow")
        frame_total.grid(row=0, column=1, padx=3, pady=3, sticky="nsew")
        fig_total = Figure(figsize=(5.5, 2.5), facecolor="black")
        ax_total = fig_total.add_subplot(111)
        ax_total.set_facecolor("black")
        ax_total.tick_params(colors="white", labelsize=8)
        ax_total.set_title("Total Power Consumption", color="yellow", fontsize=10)
        ax_total.set_xlabel("Time", color="white", fontsize=8)
        ax_total.set_ylabel("Power (kW)", color="white", fontsize=8)
        ax_total.set_ylim(0, 4000)
        ax_total.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))

        line_total, = ax_total.plot([], [],color="yellow")
        canvas_total = FigureCanvasTkAgg(fig_total, master=frame_total)
        canvas_total.get_tk_widget().pack(fill="both", expand=True)

        self.total_graph = {
            "ax": ax_total,
            "line": line_total,
            "x": [],
            "y": [],
            "canvas": canvas_total
        }

        # Bottom Panel (15 CS tanpa scroll, grid 3x5)
        cs_container = tk.Frame(self.root, bg="black")
        cs_container.grid(row=2, column=1, sticky="nsew")

        self.cs_labels, self.cs_uid_labels = [], []
        self.cs_power_labels, self.cs_duration_labels, self.cs_time = [], [], []
        self.cs_prog, self.cs_btn_start, self.cs_btn_stop = [], [], []

        for i in range(15):
            r, c = divmod(i, 5)
            frame = tk.LabelFrame(cs_container, text=f"CS {i+1}", bg="black", fg="#FFFF00", padx=2, pady=2, width=180, height=110)
            frame.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

            lbl_number = tk.Label(frame, text="Number: -", font=("Arial", 7, "bold"), bg="black", fg="#FFFF00")
            lbl_number.grid(row=0, column=0, sticky="w")

            lbl_uid = tk.Label(frame, text="Unique ID: -", font=("Arial", 7), bg="black", fg="#FFFF00")
            lbl_uid.grid(row=1, column=0, sticky="w")

            lbl_power = tk.Label(frame, text="Power: 0 kW", font=("Arial", 7), bg="black", fg="white")
            lbl_power.grid(row=2, column=0, sticky="w")

            lbl_duration = tk.Label(frame, text=f"Duration: {self.charging_duration//60} minutes",
                                    font=("Arial", 7), bg="black", fg="white")
            lbl_duration.grid(row=3, column=0, sticky="w")

            lbl_time = tk.Label(frame, text="Remaining: 0s", font=("Arial", 7, "bold"),
                                bg="black", fg="#FFFF00")
            lbl_time.grid(row=4, column=0, sticky="w")

            prog = ttk.Progressbar(frame, length=100, maximum=self.charging_duration)
            prog.grid(row=5, column=0, pady=2, sticky="ew")

            btn_start = tk.Button(frame, text="Start", command=lambda idx=i: self.start_cs(idx),
                                  bg="black", fg="#00FF00", font=("Arial", 7))
            btn_start.grid(row=0, column=1, rowspan=3, padx=2, pady=2, sticky="ns")

            btn_stop = tk.Button(frame, text="Stop", command=lambda idx=i: self.stop_cs(idx),
                                 bg="black", fg="#FF0000", font=("Arial", 7))
            btn_stop.grid(row=3, column=1, rowspan=3, padx=2, pady=2, sticky="ns")

            self.cs_labels.append(lbl_number)
            self.cs_uid_labels.append(lbl_uid)
            self.cs_power_labels.append(lbl_power)
            self.cs_duration_labels.append(lbl_duration)
            self.cs_time.append(lbl_time)
            self.cs_prog.append(prog)
            self.cs_btn_start.append(btn_start)
            self.cs_btn_stop.append(btn_stop)

        for r in range(3):
            cs_container.rowconfigure(r, weight=1)
        for c in range(5):
            cs_container.columnconfigure(c, weight=1)

    # Logic Methods
    def take_number(self):
        number = next(self.counter)
        self.queue.append(f"A{number}")
        self.refresh_queue()

    def call_number(self):
        if not self.queue:
            messagebox.showinfo("Info", "No queue available.")
            return
        number = self.queue.pop(0)
        self.refresh_queue()
        available_cs = [(i, self.get_cs_power(i)) for i in range(15) if self.cs_status[i] is None]
        if not available_cs:
            self.queue.insert(0, number)
            self.refresh_queue()
            messagebox.showinfo("Info", "All charging stations are busy.")
            return
        idx = min(available_cs, key=lambda x: x[1])[0]
        self.cs_status[idx] = number
        uid = f"UID-{number}"
        self.cs_uid[idx] = uid
        self.cs_labels[idx].config(text=f"Number: {number}")
        self.cs_uid_labels[idx].config(text=f"Unique ID: {uid}")
        self.cs_timer[idx] = self.charging_duration
        self.cs_prog[idx]["value"] = 0
        self.cs_time[idx].config(text=f"Remaining: {self.cs_timer[idx]}s")
        self.unique_ids.append(uid)
        self.refresh_unique_ids()

    def get_cs_power(self, idx):
        return self.cs_capacities[idx] if self.cs_running[idx] else 0.0

    def start_cs(self, idx):
        if self.cs_status[idx] and not self.cs_running[idx]:
            self.cs_running[idx] = True
            self.cs_index[idx] = 0

    def stop_cs(self, idx):
        if self.cs_status[idx]:
            unique_id = self.cs_uid[idx]
            entry = f"{unique_id} ({self.cs_status[idx]})"
            self.served.append(entry)
            self.list_served.insert(tk.END, entry)
            if unique_id in self.unique_ids:
                self.unique_ids.remove(unique_id)
            self.refresh_unique_ids()
            self.cs_status[idx] = None
            self.cs_uid[idx] = None
            self.cs_labels[idx].config(text="Number: -")
            self.cs_uid_labels[idx].config(text="Unique ID: -")
            self.cs_power_labels[idx].config(text="Power: 0 kW")
            self.cs_time[idx].config(text="Remaining: 0s")
            self.cs_prog[idx]["value"] = 0
            self.cs_running[idx] = False
            self.cs_timer[idx] = 0
            self.cs_energies[idx] = 0.0
            self.cs_index[idx] = 0

    def refresh_unique_ids(self):
        self.list_unique.delete(0, tk.END)
        for uid in self.unique_ids:
            self.list_unique.insert(tk.END, uid)

    def update_timers(self):
        total_power = 0.0
        now = dt.datetime.now()
        for i in range(15):
            if self.cs_running[i] and self.cs_timer[i] > 0:
                self.cs_timer[i] -= 1
                self.cs_prog[i]["value"] = self.charging_duration - self.cs_timer[i]
                self.cs_time[i].config(text=f"Remaining: {self.cs_timer[i]}s")
                index = min(self.cs_index[i], len(self.cs_data) - 1)
                cs_power = self.cs_data[index]
                self.cs_index[i] += 1
                if self.cs_index[i] >= len(self.cs_data):
                    self.cs_index[i] = 0
                self.cs_power_labels[i].config(text=f"Power: {cs_power:.0f} kW")
                total_power += cs_power
                if self.cs_timer[i] <= 0:
                    self.stop_cs(i)

        # Update total graph
        self.total_graph["x"].append(now)
        self.total_graph["y"].append(total_power)
        if len(self.total_graph["x"]) > 300:
            self.total_graph["x"] = self.total_graph["x"][-300:]
            self.total_graph["y"] = self.total_graph["y"][-300:]
        self.total_graph["line"].set_data(self.total_graph["x"], self.total_graph["y"])
        self.total_graph["ax"].relim()
        self.total_graph["ax"].autoscale_view()
        self.total_graph["ax"].margins(x=0.05)
        self.total_graph["ax"].tick_params(axis="x", rotation=30)
        self.total_graph["canvas"].draw()

        self.root.after(1000, self.update_timers)

    def update_load_graph(self):
        now = dt.datetime.now()
        self.load_graph["x"].append(now)
        load_val = 3000 + random.randint(-200, 200)
        kontrak = 4300
        tersedia = kontrak - load_val

        self.load_graph["beban"].append(load_val)
        self.load_graph["kontrak"].append(kontrak)
        self.load_graph["tersedia"].append(tersedia)

        if len(self.load_graph["x"]) > 60:
            self.load_graph["x"] = self.load_graph["x"][-60:]
            self.load_graph["beban"] = self.load_graph["beban"][-60:]
            self.load_graph["kontrak"] = self.load_graph["kontrak"][-60:]
            self.load_graph["tersedia"] = self.load_graph["tersedia"][-60:]

        self.load_graph["line_beban"].set_data(self.load_graph["x"], self.load_graph["beban"])
        self.load_graph["line_kontrak"].set_data(self.load_graph["x"], self.load_graph["kontrak"])
        self.load_graph["line_tersedia"].set_data(self.load_graph["x"], self.load_graph["tersedia"])

        self.load_graph["ax"].relim()
        self.load_graph["ax"].autoscale_view()
        self.load_graph["ax"].margins(x=0.05)
        self.load_graph["ax"].tick_params(axis="x", rotation=30)
        self.load_graph["ax"].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        self.load_graph["canvas"].draw()

        self.root.after(1000, self.update_load_graph)

    def refresh_queue(self):
        self.list_queue.delete(0, tk.END)
        for number in self.queue:
            self.list_queue.insert(tk.END, number)


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartChargingApp(root)
    root.mainloop()