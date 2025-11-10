# exp3_measurement.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# Create a Quantum Circuit with 1 qubit and 1 classical bit
qc = QuantumCircuit(1, 1)

# Apply a series of quantum gates
qc.h(0)   # Hadamard
qc.z(0)   # Phase flip
qc.x(0)   # NOT

# Measure the quantum state into the classical bit
qc.measure(0, 0)

# Visualize the circuit
print("Quantum Circuit:")
print(qc.draw())

# Simulate execution
backend = Aer.get_backend("aer_simulator")
tqc = transpile(qc, backend)
result = backend.run(tqc, shots=1024).result()
counts = result.get_counts(tqc)

# Display measurement results
print("Measurement Results:")
print(counts)

# Plot histogram
plot_histogram(counts)
plt.show()
