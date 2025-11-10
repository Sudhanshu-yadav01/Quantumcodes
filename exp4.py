# exp4_qiskit_intro.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_bloch_multivector
import matplotlib.pyplot as plt

# Create a Quantum Circuit with 1 qubit
qc = QuantumCircuit(1)

# Apply an H gate
qc.h(0)

# Visualize the circuit
print("Quantum Circuit:")
print(qc.draw())

# Simulate the state vector
backend = Aer.get_backend('statevector_simulator')
tqc = transpile(qc, backend)
result = backend.run(tqc).result()
state = result.get_statevector(tqc)

# Visualize the quantum state
print("Quantum State:")
print(state)

plot_bloch_multivector(state)
plt.show()
