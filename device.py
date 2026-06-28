class Device:
    def __init__(self, name, power_rating):
        self.name = name
        self.power_rating = power_rating  # in kW
        self.status = False

    def turn_on(self):
        self.status = True

    def turn_off(self):
        self.status = False

    def get_usage(self, hours):
        return self.power_rating * hours if self.status else 0