from solardevice import SolarDevice

ac = SolarDevice("Solar AC", 1.5)
ac.turn_on()
print(f"Usage for 5 hours: {ac.get_usage(5)} kWh")