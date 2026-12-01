import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DATA_FILE = "parking_records.csv"
TOTAL_SLOTS = 20
HOURLY_RATE = 30


class ParkingLot:
    """Stores parking slots and vehicle information."""

    def __init__(self, total_slots):
        self.total_slots = total_slots
        self.slots = {slot: None for slot in range(1, total_slots + 1)}
        self.records = []
        self.load_records()

    def load_records(self):
        if os.path.exists(DATA_FILE):
            try:
                df = pd.read_csv(DATA_FILE)
                self.records = df.to_dict("records")
                for record in self.records:
                    if record.get("Status") == "Parked":
                        slot = int(record["Slot"])
                        if slot in self.slots:
                            self.slots[slot] = record["Vehicle Number"]
            except Exception:
                self.records = []

    def save_records(self):
        columns = ["Vehicle Number", "Owner", "Slot", "Entry Time",
                   "Exit Time", "Hours", "Charge", "Status"]
        pd.DataFrame(self.records, columns=columns).to_csv(DATA_FILE, index=False)

    def park_vehicle(self, vehicle, owner):
        vehicle = vehicle.strip().upper()
        owner = owner.strip()
        if not vehicle or not owner:
            return False, "Please enter both vehicle number and owner name."
        if any(r["Vehicle Number"] == vehicle and r["Status"] == "Parked"
               for r in self.records):
            return False, "This vehicle is already parked."

        available = [slot for slot, value in self.slots.items() if value is None]
        if not available:
            return False, "Parking is full. No slots are available."

        slot = available[0]
        self.slots[slot] = vehicle
        self.records.append({
            "Vehicle Number": vehicle,
            "Owner": owner,
            "Slot": slot,
            "Entry Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Exit Time": "-",
            "Hours": 0,
            "Charge": 0,
            "Status": "Parked"
        })
        self.save_records()
        return True, f"Vehicle parked successfully in Slot {slot}."

    def release_vehicle(self, vehicle):
        vehicle = vehicle.strip().upper()
        for record in reversed(self.records):
            if record["Vehicle Number"] == vehicle and record["Status"] == "Parked":
                entry = datetime.strptime(record["Entry Time"], "%Y-%m-%d %H:%M:%S")
                exit_time = datetime.now()
                hours = max(1, int(np.ceil((exit_time - entry).total_seconds() / 3600)))
                charge = hours * HOURLY_RATE
                record["Exit Time"] = exit_time.strftime("%Y-%m-%d %H:%M:%S")
                record["Hours"] = hours
                record["Charge"] = charge
                record["Status"] = "Exited"
                self.slots[int(record["Slot"])] = None
                self.save_records()
                return True, f"Vehicle released. Parking time: {hours} hour(s). Charge: Rs. {charge}."
        return False, "No currently parked vehicle found with this number."

    def find_vehicle(self, vehicle):
        vehicle = vehicle.strip().upper()
        return [r for r in self.records if r["Vehicle Number"] == vehicle]

    def available_count(self):
        return sum(1 for value in self.slots.values() if value is None)

    def active_records(self):
        return [r for r in self.records if r["Status"] == "Parked"]


class SmartParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Parking Management System")
        self.root.geometry("1050x700")
        self.root.minsize(900, 600)
        self.parking = ParkingLot(TOTAL_SLOTS)
        self.setup_style()
        self.create_widgets()
        self.refresh_all()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Arial", 10), padding=7)
        style.configure("Treeview", rowheight=27, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))

    def create_widgets(self):
        header = tk.Frame(self.root, bg="#172554", height=82)
        header.pack(fill="x")
        tk.Label(header, text="SMART PARKING MANAGEMENT SYSTEM",
                 bg="#172554", fg="white", font=("Arial", 20, "bold")).pack(pady=(15, 2))
        tk.Label(header, text="Vehicle entry • Slot allocation • Exit billing • Reports",
                 bg="#172554", fg="#bfdbfe", font=("Arial", 10)).pack()

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=14, pady=14)

        self.dashboard_tab = ttk.Frame(self.tabs, padding=12)
        self.entry_tab = ttk.Frame(self.tabs, padding=12)
        self.records_tab = ttk.Frame(self.tabs, padding=12)
        self.reports_tab = ttk.Frame(self.tabs, padding=12)

        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.entry_tab, text="Vehicle Entry / Exit")
        self.tabs.add(self.records_tab, text="Records")
        self.tabs.add(self.reports_tab, text="Reports")

        self.build_dashboard()
        self.build_entry()
        self.build_records()
        self.build_reports()

    def build_dashboard(self):
        ttk.Label(self.dashboard_tab, text="Parking Overview",
                  font=("Arial", 17, "bold")).pack(anchor="w", pady=(0, 12))
        cards = ttk.Frame(self.dashboard_tab)
        cards.pack(fill="x")
        self.total_var = tk.StringVar()
        self.available_var = tk.StringVar()
        self.occupied_var = tk.StringVar()
        for title, variable in [
            ("Total Slots", self.total_var),
            ("Available Slots", self.available_var),
            ("Occupied Slots", self.occupied_var)
        ]:
            card = tk.Frame(cards, bg="#eff6ff", padx=18, pady=15)
            card.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(card, text=title, bg="#eff6ff", fg="#334155",
                     font=("Arial", 10)).pack()
            tk.Label(card, textvariable=variable, bg="#eff6ff", fg="#1d4ed8",
                     font=("Arial", 23, "bold")).pack(pady=5)

        ttk.Label(self.dashboard_tab, text="Parking Slot Status",
                  font=("Arial", 13, "bold")).pack(anchor="w", pady=(22, 8))
        self.slot_frame = tk.Frame(self.dashboard_tab)
        self.slot_frame.pack(anchor="w", fill="x")
        self.slot_labels = []
        for i in range(TOTAL_SLOTS):
            label = tk.Label(self.slot_frame, text=f"Slot {i+1}",
                             width=12, height=2, relief="ridge",
                             font=("Arial", 9, "bold"))
            label.grid(row=i // 5, column=i % 5, padx=6, pady=6, sticky="nsew")
            self.slot_labels.append(label)
        ttk.Label(self.dashboard_tab, text="Green = Available     Red = Occupied",
                  foreground="#475569").pack(anchor="w", pady=10)

    def build_entry(self):
        ttk.Label(self.entry_tab, text="Manage Vehicle",
                  font=("Arial", 17, "bold")).pack(anchor="w", pady=(0, 15))
        form = ttk.LabelFrame(self.entry_tab, text="Park a Vehicle", padding=15)
        form.pack(fill="x", pady=5)
        ttk.Label(form, text="Vehicle Number:").grid(row=0, column=0, sticky="w", padx=5, pady=8)
        self.vehicle_entry = ttk.Entry(form, width=28)
        self.vehicle_entry.grid(row=0, column=1, padx=5, pady=8)
        ttk.Label(form, text="Owner Name:").grid(row=1, column=0, sticky="w", padx=5, pady=8)
        self.owner_entry = ttk.Entry(form, width=28)
        self.owner_entry.grid(row=1, column=1, padx=5, pady=8)
        ttk.Button(form, text="Park Vehicle", command=self.park_vehicle).grid(
            row=2, column=1, sticky="w", padx=5, pady=10)

        exit_box = ttk.LabelFrame(self.entry_tab, text="Release a Vehicle", padding=15)
        exit_box.pack(fill="x", pady=18)
        ttk.Label(exit_box, text="Vehicle Number:").grid(row=0, column=0, sticky="w", padx=5, pady=8)
        self.exit_entry = ttk.Entry(exit_box, width=28)
        self.exit_entry.grid(row=0, column=1, padx=5, pady=8)
        ttk.Button(exit_box, text="Release Vehicle & Calculate Bill",
                   command=self.release_vehicle).grid(row=1, column=1, sticky="w", padx=5, pady=10)
        ttk.Label(self.entry_tab, text=f"Parking rate: Rs. {HOURLY_RATE} per hour (minimum 1 hour)",
                  foreground="#475569").pack(anchor="w", pady=8)

    def build_records(self):
        top = ttk.Frame(self.records_tab)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Vehicle Records", font=("Arial", 17, "bold")).pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh_records).pack(side="right")
        columns = ("Vehicle Number", "Owner", "Slot", "Entry Time", "Exit Time",
                   "Hours", "Charge", "Status")
        self.tree = ttk.Treeview(self.records_tab, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=115, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def build_reports(self):
        ttk.Label(self.reports_tab, text="Parking Reports",
                  font=("Arial", 17, "bold")).pack(anchor="w", pady=(0, 15))
        self.report_text = tk.StringVar()
        ttk.Label(self.reports_tab, textvariable=self.report_text,
                  font=("Arial", 11), justify="left").pack(anchor="w", pady=10)
        ttk.Button(self.reports_tab, text="Show Occupancy Graph",
                   command=self.show_graph).pack(anchor="w", pady=10)
        ttk.Button(self.reports_tab, text="Export Records to CSV",
                   command=self.export_csv).pack(anchor="w", pady=5)

    def park_vehicle(self):
        success, message = self.parking.park_vehicle(
            self.vehicle_entry.get(), self.owner_entry.get())
        (messagebox.showinfo if success else messagebox.showwarning)("Parking", message)
        if success:
            self.vehicle_entry.delete(0, tk.END)
            self.owner_entry.delete(0, tk.END)
        self.refresh_all()

    def release_vehicle(self):
        success, message = self.parking.release_vehicle(self.exit_entry.get())
        (messagebox.showinfo if success else messagebox.showwarning)("Vehicle Exit", message)
        if success:
            self.exit_entry.delete(0, tk.END)
        self.refresh_all()

    def refresh_all(self):
        available = self.parking.available_count()
        occupied = TOTAL_SLOTS - available
        self.total_var.set(str(TOTAL_SLOTS))
        self.available_var.set(str(available))
        self.occupied_var.set(str(occupied))
        for index, label in enumerate(self.slot_labels, start=1):
            vehicle = self.parking.slots[index]
            if vehicle is None:
                label.config(bg="#bbf7d0", fg="#14532d", text=f"Slot {index}\nAvailable")
            else:
                label.config(bg="#fecaca", fg="#7f1d1d", text=f"Slot {index}\n{vehicle}")
        self.refresh_records()
        self.update_report()

    def refresh_records(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        for record in reversed(self.parking.records):
            self.tree.insert("", "end", values=tuple(record.get(col, "") for col in
                ("Vehicle Number", "Owner", "Slot", "Entry Time", "Exit Time",
                 "Hours", "Charge", "Status")))

    def update_report(self):
        records = self.parking.records
        total_visits = len(records)
        active = len(self.parking.active_records())
        revenue = sum(float(r.get("Charge", 0) or 0) for r in records)
        occupancy = (active / TOTAL_SLOTS) * 100
        self.report_text.set(
            f"Total vehicle parking sessions: {total_visits}\n"
            f"Vehicles currently parked: {active}\n"
            f"Available slots: {self.parking.available_count()}\n"
            f"Current occupancy: {occupancy:.1f}%\n"
            f"Total revenue collected: Rs. {revenue:.2f}\n"
            f"Data file: {DATA_FILE}"
        )

    def show_graph(self):
        active = len(self.parking.active_records())
        available = self.parking.available_count()
        values = np.array([active, available])
        plt.figure(figsize=(6, 4))
        plt.bar(["Occupied", "Available"], values)
        plt.title("Current Parking Slot Status")
        plt.ylabel("Number of Slots")
        plt.tight_layout()
        plt.show()

    def export_csv(self):
        self.parking.save_records()
        messagebox.showinfo("Export", f"Records saved to {DATA_FILE}.")

    def search_vehicle(self):
        pass


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkingApp(root)
    root.mainloop()