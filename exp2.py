# exp2_multi_qubit.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# Create a Quantum Circuit with 2 qubits
qc = QuantumCircuit(2)

# Apply H gate to the first qubit
qc.h(0)

# Apply CNOT gate (control: qubit 0, target: qubit 1)
qc.cx(0, 1)

# Visualize the circuit
print("Quantum Circuit:")
print(qc.draw())

# Measure all qubits
qc.measure_all()

# Simulate on the Aer QASM simulator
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

