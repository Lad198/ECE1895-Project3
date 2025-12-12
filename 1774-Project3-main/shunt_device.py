import numpy as np
import pandas as pd
from bus import Bus
from settings import Settings

class ShuntDevice:
    def __init__(self, name: str, bus: Bus, Q_mvar: float):
        self.name = name
        self.bus = bus
        self.Q_var = Q_mvar / Settings.base_power # Positive for capacitor, negative for reactor

    def admittance(self, voltage_mag):
        """Return complex shunt admittance for this device at given voltage magnitude (in pu)."""
        return 1j * self.Q_var / (voltage_mag ** 2)