import os
import json
from device import Device
from smart_device import SmartDevice
from solardevice import SolarDevice
from room import Room
from tracker import UsageTracker
from budget import BudgetPlanner
from planner import PlannerEngine
from forecast_strategy import MLForecast
from predictor import Predictor
from visualizer import plot_usage

SETUP_FILE = "appliance_setup.json"

def calculate_tn_tariff(units):
    slabs = [
        (400, 4.95),
        (100, 6.65),
        (100, 8.80),
        (200, 9.95),
        (200, 11.05),
        (float('inf'), 12.15)
    ]
    remaining = units
    total_cost = 0
    for slab_units, rate in slabs:
        if remaining <= 0:
            break
        used = min(remaining, slab_units)
        total_cost += used * rate
        remaining -= used
    return total_cost

def save_setup(rooms, filename=SETUP_FILE):
    data = []
    for room in rooms:
        devices = [{"name": d.name, "power": d.power_rating, "type": type(d).__name__} for d in room.devices]
        data.append({"room": room.name, "devices": devices})
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

def load_setup(filename=SETUP_FILE):
    with open(filename) as f:
        data = json.load(f)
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

def setup_rooms_interactively():
    rooms = []
    num_rooms = int(input("How many rooms do you want to add? "))
    for r in range(num_rooms):
        print(f"\nRoom {r+1}:")
        room_name = input("Enter room name: ")
        room = Room(room_name)

        num_device_types = int(input(f"How many different device types in {room_name}? "))
        for i in range(num_device_types):
            print(f"\nDevice Type {i+1} in {room_name}:")
            device_type = input("Type (normal/smart/solar): ").strip().lower()
            base_name = input("Device name (e.g., fan, light): ")
            power = float(input("Power rating in kW: "))
            quantity = int(input(f"How many {base_name}s in {room_name}? "))

            for j in range(quantity):
                device_name = f"{base_name}_{j+1}"
                if device_type == "smart":
                    device = SmartDevice(device_name, power)
                elif device_type == "solar":
                    device = SolarDevice(device_name, power)
                else:
                    device = Device(device_name, power)
                device.turn_on()
                room.add_device(device)
                print(f"Added {device_name} to {room_name} and turned ON.")
        rooms.append(room)
    return rooms

# Main flow
monthly_budget = float(input("Enter monthly budget (₹): "))
daily_budget = monthly_budget / 30

if os.path.exists(SETUP_FILE):
    use_existing = input("Use yesterday’s appliance setup? (yes/no): ").strip().lower()
    if use_existing == "yes":
        rooms = load_setup()
    else:
        rooms = setup_rooms_interactively()
        save_setup(rooms)
else:
    rooms = setup_rooms_interactively()
    save_setup(rooms)

# Daily usage selection
used_devices = []
device_hours = {}
print("\n Select devices used today:")
for room in rooms:
    print(f"\nRoom: {room.name}")
    for device in room.devices:
        use_today = input(f"Use {device.name} today? (yes/no): ").strip().lower()
        if use_today == "yes":
            used_devices.append(device)
            hours = float(input(f"Enter usage hours for {device.name}: "))
            device_hours[device.name] = hours

# Calculate total usage
total_usage = sum(d.get_usage(device_hours[d.name]) for d in used_devices)

# Log usage
tracker = UsageTracker()
for room in rooms:
    room_usage = sum(d.get_usage(device_hours[d.name]) for d in room.devices if d.name in device_hours)
    tracker.log_usage(room.name, room_usage)

# Slab-based cost calculation
monthly_usage_so_far = tracker.get_monthly_usage()
projected_monthly_usage = monthly_usage_so_far + total_usage
cost_today = calculate_tn_tariff(projected_monthly_usage) - calculate_tn_tariff(monthly_usage_so_far)
cost = cost_today

# Budget tracking
print(f"\n Total usage across all rooms: {total_usage:.2f} kWh")
print(f" Today's cost: ₹{cost:.2f}")
print(f" Daily budget: ₹{daily_budget:.2f}")
within_budget = cost <= daily_budget
print(" Within daily budget!" if within_budget else "WARNING: Over daily budget!")

# Warning and suggestions
if not within_budget:
    projected_monthly_cost = calculate_tn_tariff(projected_monthly_usage)
    excess = projected_monthly_cost - monthly_budget
    print(f"\n Warning: At this rate, you may exceed your monthly budget by ₹{excess:.2f}.")

    print("\n Suggested adjustments:")
    high_usage = []
    for device in used_devices:
        usage = device.get_usage(device_hours[device.name])
        device_cost = usage * 12.15  # worst-case slab rate
        if device_cost > 5:
            high_usage.append((device.name, device_cost))

    if high_usage:
        high_usage.sort(key=lambda x: x[1], reverse=True)
        for name, cost in high_usage:
            print(f"→ Reduce usage of {name} (₹{cost:.2f}/day)")
    else:
        print("→ All devices are low-cost. Consider reducing overall usage hours.")

# Suggestions
planner = PlannerEngine([total_usage])
print(planner.suggest_savings())

# Forecasting
usage_history = [6.8, 7.1, 7.4, 7.2, total_usage]
predictor = Predictor(strategy=MLForecast())
forecast = predictor.forecast_next(usage_history)
print(f" Forecasted next usage: {forecast:.2f} kWh")

# Visualization
plot_usage(usage_history + [forecast])