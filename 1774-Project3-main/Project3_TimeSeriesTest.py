from circuit import Circuit
from time_series import TimeSeries

"""
Forget this test, I got rid of solar
"""

# Create circuit
circuit = Circuit("TimeSeries Test")

# Add buses
circuit.add_bus("Bus1", 230)
circuit.add_bus("Bus2", 230)
circuit.add_bus("Bus3", 230)

# Add conductor, bundle, and geometry (basic placeholders)
circuit.add_conductor("ACSR", diam=0.03, GMR=0.01, resistance=0.2, ampacity=400)
circuit.add_bundle("Bundle1", num_conductors=1, spacing=0.4, conductor="ACSR")
circuit.add_geometry("Geo1", 0, 0, 5, 5, 10, 10)

# Connect buses with lines
circuit.add_transmission_line("Line12", "Bus1", "Bus2", "Bundle1", "Geo1", length=100)
circuit.add_transmission_line("Line23", "Bus2", "Bus3", "Bundle1", "Geo1", length=100)


# Add generator at Bus1 (Slack)
circuit.add_generator_element("Gen1", "Bus1", 70, 1.0, 0.12, 0.1, 0.1, 0, 'yes')

# Add constant generator at Bus3 (PV)
circuit.add_generator_element("Gen2", "Bus3", 50, 1.0, 0.12, 0.1, 0.1, 0, 'yes')

# Add load at Bus2
circuit.add_load_element("Load1", "Bus2", 120, 30)

# Add solar panel at Bus2 (same as load)
from solar import Solar
circuit.solar_panels = {}
circuit.solar_panels["Solar1"] = Solar("Solar1", circuit.buses["Bus2"], max_power=100)

# Run time-series simulation
ts = TimeSeries(circuit)
ts.simulate_day()

# Plot voltage over time at all buses
for bus in circuit.buses:
    ts.plot_voltage_over_time(bus)
