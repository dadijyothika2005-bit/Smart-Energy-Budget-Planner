from device import Device

class SolarDevice(Device):
    def get_usage(self, hours):
        base_usage = super().get_usage(hours)
        return base_usage * 0.5  # 50% offset due to solar power