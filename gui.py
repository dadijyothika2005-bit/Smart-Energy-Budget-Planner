import tkinter as tk
from tkinter import messagebox
import json
from device import Device
from smart_device import SmartDevice
from solardevice import SolarDevice
from room import Room
from tracker import UsageTracker
from forecast_strategy import MLForecast
from predictor import Predictor
from planner import PlannerEngine
from visualizer import plot_usage

SETUP_FILE = "appliance_setup.json"

def calculate_tn_tariff(units):
    slabs = [(400, 4.95), (100, 6.65), (100, 8.80), (200, 9.95), (200, 11.05), (float('inf'), 12.15)]
    remaining = units
    total_cost = 0
    for slab_units, rate in slabs:
        if remaining <= 0:
            break
        used = min(remaining, slab_units)
        total_cost += used * rate
        remaining -= used
    return total_cost

def load_setup():
 
    try:
        with open(SETUP_FILE) as f:
            data = json.load(f)
            print("Raw JSON data:", data)  # NEW: Print full contents
            print("Rooms loaded:", [entry["room"] for entry in data])  # NEW: Print room names
    except Exception as e:
        print("Error loading setup:", e)
        messagebox.showerror("Setup Error", f"Error loading setup: {e}")
        return []
    

    rooms = []
    for entry in data:
        room = Room(entry["room"])
        for d in entry["devices"]:
            if d["type"] == "SmartDevice":
                device = SmartDevice(d["name"], d["power"])
            elif d["type"] == "SolarDevice":
                device = SolarDevice(d["name"], d["power"])
            else:
                device = Device(d["name"], d["power"])
            device.turn_on()
            room.add_device(device)
        rooms.append(room)
    return rooms

def show_result(result):
    result_window = tk.Toplevel(root)
    result_window.title("Energy Report")
    result_window.geometry("600x400")

    text = tk.Text(result_window, wrap="word")
    text.insert("1.0", result)
    text.pack(expand=True, fill="both")

    scrollbar = tk.Scrollbar(result_window, command=text.yview)
    scrollbar.pack(side="right", fill="y")
    text.config(yscrollcommand=scrollbar.set)

def calculate():
    daily_budget = monthly_budget_var.get() / 30
    total_usage = 0
    used = []

    for room in rooms:
        for device in room.devices:
            if device.name in device_vars and device_vars[device.name].get():
                try:
                    hours = float(hour_vars[device.name].get())
                    if hours > 0:
                        usage = device.get_usage(hours)
                        total_usage += usage
                        used.append((device, hours))
                except:
                    messagebox.showerror("Input Error", f"Invalid hours for {device.name}")
                    return

    if not used:
        messagebox.showwarning("No Devices Selected", "Please select at least one device and enter usage hours.")
        return

    tracker = UsageTracker()
    for room in rooms:
        room_usage = sum(d.get_usage(hour_vars[d.name].get()) for d in room.devices if d.name in device_vars and device_vars[d.name].get())
        tracker.log_usage(room.name, room_usage)

    monthly_usage_so_far = tracker.get_monthly_usage()
    projected_monthly_usage = monthly_usage_so_far + total_usage
    cost_today = calculate_tn_tariff(projected_monthly_usage) - calculate_tn_tariff(monthly_usage_so_far)

    result = f"\nTotal usage: {total_usage:.2f} kWh\nToday's cost: ₹{cost_today:.2f}\nDaily budget: ₹{daily_budget:.2f}\n"
    result += "Within daily budget!\n" if cost_today <= daily_budget else "WARNING: Over daily budget!\n"

    if cost_today > daily_budget:
        projected_monthly_cost = calculate_tn_tariff(projected_monthly_usage)
        excess = projected_monthly_cost - monthly_budget_var.get()
        result += f"\nWarning: You may exceed monthly budget by ₹{excess:.2f}\n\nSuggested adjustments:\n"
        high_usage = []
        for device, hrs in used:
            usage = device.get_usage(hrs)
            device_cost = usage * 12.15
            if device_cost > 5:
                high_usage.append((device.name, device_cost))
        if high_usage:
            high_usage.sort(key=lambda x: x[1], reverse=True)
            for name, cost in high_usage:
                result += f"→ Reduce usage of {name} (₹{cost:.2f}/day)\n"
        else:
            result += "→ All devices are low-cost. Consider reducing overall usage hours.\n"

    planner = PlannerEngine([total_usage])
    result += "\n" + planner.suggest_savings()

    usage_history = [6.8, 7.1, 7.4, 7.2, total_usage]
    predictor = Predictor(strategy=MLForecast())
    forecast = predictor.forecast_next(usage_history)
    result += f"\nForecasted next usage: {forecast:.2f} kWh"

    plot_usage(usage_history + [forecast])  # Ensure this uses plt.show(block=False)
    show_result(result)

# GUI setup
root = tk.Tk()
root.title("Smart Energy Budget Planner")
root.geometry("700x600")

monthly_budget_var = tk.DoubleVar()
device_vars = {}
hour_vars = {}

tk.Label(root, text="Monthly Budget (₹):").pack()
tk.Entry(root, textvariable=monthly_budget_var).pack()

tk.Label(root, text="Select Devices Used Today:").pack()

rooms = load_setup()
device_frame = tk.Frame(root)
device_frame.pack()

for room in rooms:
    tk.Label(device_frame, text=f"Room: {room.name}", font=("Arial", 10, "bold")).pack()
    for device in room.devices:
        frame = tk.Frame(device_frame)
        frame.pack(anchor="w")
        var = tk.BooleanVar()
        hrs = tk.DoubleVar()
        device_vars[device.name] = var
        hour_vars[device.name] = hrs
        tk.Checkbutton(frame, text=device.name, variable=var).pack(side="left")
        tk.Label(frame, text="Hours:").pack(side="left")
        tk.Entry(frame, textvariable=hrs, width=5).pack(side="left")

tk.Button(root, text="Calculate Usage", command=calculate, bg="green", fg="white").pack(pady=10)

root.mainloop()