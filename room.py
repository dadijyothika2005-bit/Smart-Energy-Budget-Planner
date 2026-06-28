class Room:
    def __init__(self, name):
        self.name = name
        self.devices = []

    def add_device(self, device):
        self.devices.append(device)

    def total_usage(self, hours):
        return sum(device.get_usage(hours) for device in self.devices)