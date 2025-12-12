import numpy as np
from jacobian import Jacobian
from power_flow import Power_Flow

class TimeSeries:
    def __init__(self, circuit, hours=24, compensation: bool = True, Q_var=20):
        self.circuit = circuit                      # Power system circuit instance
        self.hours = hours                          # Number of hours to simulate
        self.history = []                           # Stores voltage profiles per hour
        self.Compensation = compensation            # Enable or disable shunt injection logic
        self.Q_var = Q_var                          # MVAR size of each auto-injected shunt capacitor

    def simulate_day(self):
        # Define voltage thresholds and shunt MVAR settings for each bus
        voltage_shunt_rules = {
            "Bus3": {"threshold": 0.90, "Q_mvar": self.Q_var},
            "Bus4": {"threshold": 0.90, "Q_mvar": self.Q_var},
            "Bus5": {"threshold": 0.90, "Q_mvar": self.Q_var},
        }
        print(f"\n📆 Running 24-hour time-series simulation...")

        # Store original load settings to scale dynamically later
        original_loads = {
            name: (load.real_power, load.reactive_power)
            for name, load in self.circuit.loads.items()
        }

        for hour in range(self.hours):
            # Daily load multiplier: sinusoidal profile (low at midnight, peak midday)
            load_multiplier = 0.6 + 0.4 * np.sin(np.pi * hour / 24)

            # Scale all loads based on current hour
            for name, load in self.circuit.loads.items():
                base_p, base_q = original_loads[name]
                load.real_power = base_p * load_multiplier
                load.reactive_power = base_q * load_multiplier

            # Reset real/reactive power balance at each bus
            self.circuit.real_power = {bus: 0 for bus in self.circuit.buses}
            self.circuit.reactive_power = {bus: 0 for bus in self.circuit.buses}
            for gen in self.circuit.generators.values():
                self.circuit.real_power[gen.bus.name] += gen.mw_setpoint
            for load in self.circuit.loads.values():
                self.circuit.real_power[load.bus.name] -= load.real_power
                self.circuit.reactive_power[load.bus.name] -= load.reactive_power

            # Print debug information for this hour
            print(f"Hour {hour}: Multiplier = {load_multiplier:.3f}")
            for name, load in self.circuit.loads.items():
                print(f"  {name}: P = {load.real_power:.2f} MW, Q = {load.reactive_power:.2f} MVAR")
            for name, bus in self.circuit.buses.items():
                print(f"  {name}: V = {bus.vpu:.4f} p.u., δ = {np.degrees(bus.delta):.2f}°")

            # Flat start: reset all non-slack buses to 1.0 p.u. and 0 rad
            for bus in self.circuit.buses.values():
                if bus.bus_type != 'slack':
                    bus.vpu = 1.0
                    bus.delta = 0.0

            # Run power flow
            self.circuit.calc_ybus()
            jacobian = Jacobian(self.circuit)
            powerflow = Power_Flow(self.circuit, jacobian)
            converged = powerflow.solve(self.circuit.buses, self.circuit.ybus, suppress_output=True)

            if converged:
                # Save voltages from this time step
                voltages = {bus: self.circuit.buses[bus].vpu for bus in self.circuit.buses}
                self.history.append((hour, voltages.copy(), converged))
            else:
                print(f"⚠️ Skipping hour {hour}: power flow did not converge.")

            # If enabled, perform voltage-based shunt capacitor injection
            if converged and self.Compensation == True:
                for bus_name, rule in voltage_shunt_rules.items():
                    v = self.circuit.buses[bus_name].vpu
                    if v < rule["threshold"]:
                        shunt_name = f"AutoShunt_{hour}_{bus_name}"
                        if shunt_name not in self.circuit.shunt_devices:
                            print(f"⚡ Injecting {rule['Q_mvar']} MVAR at {bus_name} (V = {v:.3f})")
                            self.circuit.add_shunt_device(shunt_name, bus_name, rule["Q_mvar"])

                # Re-run power flow to reflect newly added shunts
                for bus in self.circuit.buses.values():
                    if bus.bus_type != 'slack':
                        bus.vpu = 1.0
                        bus.delta = 0.0
                self.circuit.calc_ybus()
                jacobian = Jacobian(self.circuit)
                powerflow = Power_Flow(self.circuit, jacobian)
                powerflow.solve(self.circuit.buses, self.circuit.ybus, suppress_output=True)

        print("\n✅ Time-series simulation completed.\n")

    def plot_shunt_injections_over_time(self):
        import matplotlib.pyplot as plt
        from collections import defaultdict

        # Tally shunt injections by hour and bus
        shunt_counts = defaultdict(lambda: defaultdict(int))
        for name, shunt in self.circuit.shunt_devices.items():
            if "AutoShunt" in name:
                try:
                    parts = name.split("_")
                    hour = int(parts[1])
                    bus = parts[2]
                    shunt_counts[hour][bus] += 1
                except:
                    continue  # Skip if the name isn't formatted correctly

        # Identify all buses and hours involved
        hours = list(range(self.hours))
        buses = sorted({bus for hourly in shunt_counts.values() for bus in hourly})

        # Build per-bus time series for stacked bar chart
        data_per_bus = {bus: [shunt_counts[h].get(bus, 0) for h in hours] for bus in buses}

        # Plot stacked bar chart of shunt injections
        plt.figure(figsize=(10, 5))
        bottom = [0] * self.hours
        for bus in buses:
            plt.bar(hours, data_per_bus[bus], bottom=bottom, label=bus)
            bottom = [sum(x) for x in zip(bottom, data_per_bus[bus])]

        plt.title("Shunt Capacitor Injections Over Time")
        plt.xlabel("Hour")
        plt.ylabel("Number of Shunts Injected")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def plot_voltage_over_time(self, bus_name):
        import matplotlib.pyplot as plt

        # Extract time and voltage series from stored history
        times = [h for h, _, _ in self.history]
        voltages = [v[bus_name] for _, v, _ in self.history]

        # Plot voltage vs. time for given bus
        plt.figure()
        plt.plot(times, voltages, marker='o')
        plt.title(f'Voltage Profile Over Time at {bus_name}')
        plt.xlabel('Hour')
        plt.ylabel('Voltage (p.u.)')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

