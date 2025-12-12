from jacobian import Jacobian
from power_flow import Power_Flow
from settings import Settings

class Balance:
    def __init__(self, circuit):
        self.circuit = circuit

    def auto_shunt_balance(self, v_target=1.0, v_tolerance=0.02, max_steps=30):
        print(f"\n⚙️ Starting auto-balancing: Target = {v_target} ± {v_tolerance} p.u.\n")

        # Step 0: Perform initial power flow and store baseline solution
        self.circuit.calc_ybus()
        jacobian = Jacobian(self.circuit)
        powerflow = Power_Flow(self.circuit, jacobian)
        powerflow.solve(self.circuit.buses, self.circuit.ybus, suppress_output=True)

        # Helper to compute mean voltage deviation (excluding slack bus)
        def get_mean_delta_v():
            return sum(abs(bus.vpu - v_target) for bus in self.circuit.buses.values() if bus.bus_type != 'slack') / (len(self.circuit.buses) - 1)

        # Store best solution seen so far (voltages and shunt devices)
        best_voltages = {name: (bus.vpu, bus.delta) for name, bus in self.circuit.buses.items()}
        best_shunt_devices = self.circuit.shunt_devices.copy()
        best_delta_v = get_mean_delta_v()

        # Main iterative loop: try up to max_steps shunt adjustments
        for step in range(max_steps):
            improved = False

            for bus_name, bus in self.circuit.buses.items():
                if bus.bus_type == "slack":
                    continue

                delta_v = v_target - bus.vpu
                if abs(delta_v) < v_tolerance or not (0.5 < bus.vpu < 1.5):
                    continue  # Skip if voltage is already close to target or too unstable

                # Estimate reactive power injection needed (±5 MVAR clamp)
                q_mvar = max(min(delta_v * bus.vpu * Settings.base_power, 5), -5)
                shunt_name = f"AutoShunt_{bus_name}_step{step+1}"
                self.circuit.add_shunt_device(shunt_name, bus_name, q_mvar)

                # Reset system to flat start before solving again
                for b in self.circuit.buses.values():
                    b.set_voltage_and_delta(1.0, 0.0)

                self.circuit.calc_ybus()
                jacobian = Jacobian(self.circuit)
                powerflow = Power_Flow(self.circuit, jacobian)
                converged = powerflow.solve(self.circuit.buses, self.circuit.ybus, suppress_output=True)

                # If solution doesn't converge, remove the shunt and skip
                if not converged:
                    del self.circuit.shunt_devices[shunt_name]
                    continue

                # Evaluate new solution's mean voltage error
                new_delta_v = get_mean_delta_v()
                if new_delta_v < best_delta_v:
                    # Keep this as the best configuration
                    best_delta_v = new_delta_v
                    best_voltages = {name: (bus.vpu, bus.delta) for name, bus in self.circuit.buses.items()}
                    best_shunt_devices = self.circuit.shunt_devices.copy()
                    improved = True
                else:
                    # Revert the change if it didn’t improve the result
                    del self.circuit.shunt_devices[shunt_name]
                    self.circuit.calc_ybus()

            # Stop early if no improvement was made this iteration
            if not improved:
                break

        # Restore best configuration found
        self.circuit.shunt_devices = best_shunt_devices.copy()
        for name, (v, d) in best_voltages.items():
            self.circuit.buses[name].set_voltage_and_delta(v, d)

        # Print final summary
        print("\n✅ Final mean ΔV: {:.4f} p.u. from target = {:.1f}".format(best_delta_v, v_target))
        print("\nFinal Bus Voltages (Balanced):")
        for bus_name in self.circuit.bus_order:
            bus = self.circuit.buses[bus_name]
            print(f"{bus_name}: V = {bus.vpu:.5f} p.u., δ = {bus.delta:.5f}°")

        print("\nFinal Shunt Device MVAR Contributions:")
        contributions = {}
        for name, shunt in self.circuit.shunt_devices.items():
            bus = shunt.bus.name
            q_mvar = round(shunt.Q_var * Settings.base_power, 4)
            contributions[bus] = contributions.get(bus, 0) + q_mvar

        for bus, q in contributions.items():
            print(f"{bus}: {q:+.2f} MVAR")
