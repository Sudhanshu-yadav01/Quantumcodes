# exp1_single_qubit.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_bloch_multivector
import matplotlib.pyplot as plt

# Create a Quantum Circuit with 1 qubit
qc = QuantumCircuit(1)

# Apply gates
qc.x(0)   # X gate (NOT)
qc.z(0)   # Z gate (Phase Flip)
qc.h(0)   # H gate (Hadamard)

# Visualize the circuit
print("Quantum Circuit:")
print(qc.draw())

# Simulate the quantum state (statevector)
backend = Aer.get_backend('statevector_simulator')
tqc = transpile(qc, backend)
result = backend.run(tqc).result()
state = result.get_statevector(tqc)

# Show results
print("Final Quantum State:")
print(state)

# Bloch sphere
plot_bloch_multivector(state)
plt.show()
