import matplotlib.pyplot as plt
import numpy as np
from settings import Settings

class Visualizer:
    def __init__(self, circuit):
        self.circuit = circuit

    def plot_voltage_profile(self):
        bus_names = list(self.circuit.buses.keys())
        voltages = [self.circuit.buses[name].vpu for name in bus_names]

        plt.figure()
        plt.bar(bus_names, voltages)
        plt.axhline(1.0, color='gray', linestyle='--', label='1.0 p.u.')
        plt.title('Bus Voltage Magnitudes')
        plt.ylabel('Voltage (p.u.)')
        plt.xlabel('Bus')
        plt.ylim([0.8, 1.2])
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_voltage_angles(self):
        bus_names = list(self.circuit.buses.keys())
        angles_deg = [np.degrees(self.circuit.buses[name].delta) for name in bus_names]

        plt.figure()
        plt.plot(bus_names, angles_deg, marker='o')
        plt.title('Bus Voltage Angles')
        plt.ylabel('Angle (degrees)')
        plt.xlabel('Bus')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_shunt_mvar_distribution(self):
        shunt_info = {}
        for name, device in self.circuit.shunt_devices.items():
            bus_name = device.bus.name
            q = device.Q_var * Settings.base_power  # Convert back to MVAR
            shunt_info[bus_name] = shunt_info.get(bus_name, 0) + q

        if not shunt_info:
            print("No shunt devices to plot.")
            return

        buses = list(shunt_info.keys())
        q_mvar = [shunt_info[bus] for bus in buses]

        plt.figure()
        plt.bar(buses, q_mvar)
        plt.title('Shunt MVAR Compensation by Bus')
        plt.ylabel('Reactive Power (MVAR)')
        plt.xlabel('Bus')
        plt.axhline(0, color='black', linewidth=0.8)
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_reactive_power_flow(self):
        q_flow = {}
        for load in self.circuit.loads.values():
            bus = load.bus.name
            q = load.reactive_power
            q_flow[bus] = q_flow.get(bus, 0) + q

        if not q_flow:
            print("No load data available for reactive power plot.")
            return

        buses = list(q_flow.keys())
        q_values = [q_flow[b] for b in buses]

        plt.figure()
        plt.bar(buses, q_values)
        plt.title('Reactive Power Demand per Bus')
        plt.ylabel('Q (MVAR)')
        plt.xlabel('Bus')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_line_losses(self):
        line_names = []
        losses = []

        for name, line in self.circuit.transmission_lines.items():
            bus1 = line.bus1.name
            bus2 = line.bus2.name
            v1 = self.circuit.buses[bus1].vpu * np.exp(1j * self.circuit.buses[bus1].delta)
            v2 = self.circuit.buses[bus2].vpu * np.exp(1j * self.circuit.buses[bus2].delta)
            z = line.impedance_pu
            i_line = (v1 - v2) / z
            s_loss = abs(i_line)**2 * z
            line_names.append(name)
            losses.append(s_loss.real * Settings.base_power)  # MW

        plt.figure()
        plt.bar(line_names, losses)
        plt.title('Active Power Loss per Transmission Line')
        plt.ylabel('Loss (MW)')
        plt.xlabel('Line')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_voltage_deviation(self, v_target=1.0):
        bus_names = list(self.circuit.buses.keys())
        v_deviation = [self.circuit.buses[name].vpu - v_target for name in bus_names]

        plt.figure()
        plt.bar(bus_names, v_deviation)
        plt.title('Voltage Deviation from Target')
        plt.axhline(0, color='gray', linestyle='--')
        plt.ylabel('ΔV (p.u.)')
        plt.xlabel('Bus')
        plt.grid(True)
        plt.tight_layout()
        plt.show()