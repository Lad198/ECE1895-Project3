from circuit import Circuit
from jacobian import Jacobian
import numpy as np
import pandas as pd

class Power_Flow:

    def __init__(self, circuit: Circuit, jacobian: Jacobian):
        self.circuit = circuit
        self.jacobian = jacobian

    def solve(self, buses, ybus, tol=0.00001, max_iter=50, suppress_output=False):
        converged = False
        count = 0

        for iteration in range(max_iter):
            count += 1
            self.circuit.radians = 1
            mismatch_df = self.circuit.compute_power_mismatch(buses, ybus)

            delta_P = []
            delta_Q = []

            for bus_name in self.circuit.bus_order:
                bus_type = buses[bus_name].bus_type
                if bus_type != 'slack':
                    delta_P.append(mismatch_df.loc[mismatch_df["Bus"] == bus_name, "Delta_P"].values[0])

            for bus_name in self.circuit.bus_order:
                bus_type = buses[bus_name].bus_type
                if bus_type == 'PQ':
                    delta_Q.append(mismatch_df.loc[mismatch_df["Bus"] == bus_name, "Delta_Q"].values[0])

            mismatch_vector = np.array(delta_P + delta_Q)
            max_mismatch = np.max(np.abs(mismatch_vector))

            if max_mismatch < tol:
                if not suppress_output:
                    print("\n✅ Power flow converged.")
                converged = True
                break

            J = self.jacobian.compute_jacobian().values
            delta_x = np.linalg.solve(J, mismatch_vector)

            if iteration < 10:
                delta_x[:len(self.jacobian.non_slack_buses)] *= 0.3
                delta_x[len(self.jacobian.non_slack_buses):] *= 0.5

            delta_idx = 0
            for bus in self.jacobian.non_slack_buses:
                buses[bus].delta += delta_x[delta_idx]
                delta_idx += 1
            for bus in self.jacobian.pq_buses:
                buses[bus].vpu += delta_x[delta_idx]
                buses[bus].vpu = max(min(buses[bus].vpu, 1.5), 0.5)
                delta_idx += 1

            for bus in buses.values():
                if np.isnan(bus.vpu) or np.isnan(bus.delta):
                    if not suppress_output:
                        print(f"\n❌ NaN detected at {bus.name}. Aborting iteration.")
                    return False  # signal failure

        if not suppress_output:
            if not converged:
                print("\n❌ Power flow did NOT converge after max iterations.")

            print(f"\nFinal Bus Voltages on iteration  {count} :")
            for bus in self.circuit.bus_order:
                v = buses[bus].vpu
                delta_deg = np.degrees(buses[bus].delta)
                print(f"{bus}: V = {v:.5f} p.u., δ = {delta_deg:.5f}°")

        return converged
