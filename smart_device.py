from device import Device

class SmartDevice(Device):
    def __init__(self, name, power_rating, wifi_enabled=True):
        super().__init__(name, power_rating)
        self.wifi_enabled = wifi_enabled

    def connect_to_network(self):
        return f"{self.name} connected to Wi-Fi." if self.wifi_enabled else f"{self.name} has no Wi-Fi."