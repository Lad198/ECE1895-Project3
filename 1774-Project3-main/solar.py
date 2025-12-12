from bus import Bus

# === Solar Class ===
class Solar:
    def __init__(self, name: str, bus: Bus, max_power: float, active: bool = True):
        self.name = name
        self.bus = bus
        self.max_power = max_power  # in MW
        self.active = active  # whether it is currently injecting power

    def get_power_output(self):
        return self.max_power if self.active else 0.0