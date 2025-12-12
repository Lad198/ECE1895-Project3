from circuit import Circuit
from jacobian import Jacobian
from power_flow import Power_Flow
from balance import Balance
from visualizer import Visualizer
from time_series import TimeSeries
import numpy as np

# Creating Circuit for 7-bus powerworld system
circuit1 = Circuit("circuit1")

# Creating all buses for the circuit
circuit1.add_bus("Bus1", 20)
circuit1.add_bus("Bus2", 230)
circuit1.add_bus("Bus3", 230)
circuit1.add_bus("Bus4", 230)
circuit1.add_bus("Bus5", 230)
circuit1.add_bus("Bus6", 230)
circuit1.add_bus("Bus7", 18)

# Creating Conductor used in the T-Lines of the circuit
circuit1.add_conductor("Partridge", 0.642, 0.0217, 0.385, 460)

# Creating the geometry of the lines used in the circuit
circuit1.add_geometry("Geometry 1", 0, 0, 19.5, 0, 39, 0)

# Creating the Bundling used by the T-Lines in the circuit
circuit1.add_bundle("Bundle 1", 2, 1.5, circuit1.conductors["Partridge"].name)

# Creating the transformers used in the circuit
circuit1.add_transformer("T1", circuit1.buses["Bus1"].name, circuit1.buses["Bus2"].name, 125, 8.5, 10,'delta-y',(100/230**2),'yes')
circuit1.add_transformer("T2", circuit1.buses["Bus6"].name, circuit1.buses["Bus7"].name, 200, 10.5, 12,'y-delta',0,'no')

# Creating the T-Lines used in the circuit
circuit1.add_transmission_line("Line 1", circuit1.buses["Bus2"].name, circuit1.buses["Bus4"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 10)
circuit1.add_transmission_line("Line 2", circuit1.buses["Bus2"].name, circuit1.buses["Bus3"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 25)
circuit1.add_transmission_line("Line 3", circuit1.buses["Bus3"].name, circuit1.buses["Bus5"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 20)
circuit1.add_transmission_line("Line 4", circuit1.buses["Bus4"].name, circuit1.buses["Bus6"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 20)
circuit1.add_transmission_line("Line 5", circuit1.buses["Bus5"].name, circuit1.buses["Bus6"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 10)
circuit1.add_transmission_line("Line 6", circuit1.buses["Bus4"].name, circuit1.buses["Bus5"].name,
                               circuit1.bundles["Bundle 1"].name, circuit1.geometry["Geometry 1"].name, 35)

circuit1.add_generator_element("Generator 1", circuit1.buses["Bus1"].name, 100, circuit1.buses["Bus1"].vpu,0.12,0.05,0.14,0,'yes' )
circuit1.add_generator_element("Generator 2", circuit1.buses["Bus7"].name, 200, circuit1.buses["Bus7"].vpu, 0.12,0.05,0.14,(100/18**2),'yes')

circuit1.add_load_element("Load 1", circuit1.buses["Bus3"].name, 110, 200)
circuit1.add_load_element("Load 2", circuit1.buses["Bus4"].name, 100, 70)
circuit1.add_load_element("Load 3", circuit1.buses["Bus5"].name, 100, 100)

#circuit1.add_shunt_device("Capacitor 1", "Bus3", 150)
#circuit1.add_shunt_device("Capacitor 2", "Bus5", 35)

circuit1.calc_ybus()
jacobian = Jacobian(circuit1)


#Testing the power flow over a day and preventing a drop below .9 Vpu with automatic shunt capacitors
ts = TimeSeries(circuit1,hours = 24,compensation = True, Q_var = 50)
ts.simulate_day()
# Plotting which bus used a shunt capacitor and at what hour
ts.plot_shunt_injections_over_time()
# === Plot voltage profile over time at key buses ===
for bus in ["Bus3", "Bus4", "Bus5"]:  # These are the load buses
    ts.plot_voltage_over_time(bus)


#Testing the Dynamic Reactive Power Compensation and graphing (aka finding recommended shunt values to correct circuit)
"""
#powerflow = Power_Flow(circuit1, jacobian)
#powerflow.solve(circuit1.buses, circuit1.ybus)
# === Run time-series simulation ===
#balance = Balance(circuit1)
#balance.auto_shunt_balance(v_target=1.0, v_tolerance=0.01, max_steps=30)

# Visualize the results
viz = Visualizer(circuit1)
viz.plot_voltage_profile()       # Bar chart of bus voltages
viz.plot_voltage_angles()        # Line chart of bus voltage angles
viz.plot_shunt_mvar_distribution()  # Bar chart of shunt MVARs
viz.plot_reactive_power_flow()
viz.plot_line_losses()
viz.plot_voltage_deviation()
"""