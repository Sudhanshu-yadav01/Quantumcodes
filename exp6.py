# exp6_grover.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.circuit.library import GroverOperator
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# Oracle: mark |11> by giving it a -1 phase (CZ does that on |11>)
oracle = QuantumCircuit(2, name="Oracle")
oracle.cz(0, 1)                 # <-- keep as a QuantumCircuit (do NOT .to_gate())

# Build the Grover operator from the circuit oracle
grover_op = GroverOperator(oracle)

# Main circuit
qc = QuantumCircuit(2, 2)
qc.h([0, 1])                    # superposition
qc.append(grover_op, [0, 1])    # one Grover iteration is optimal for 2 qubits
qc.measure([0, 1], [0, 1])

print("Quantum Circuit:")
print(qc.draw())

# Simulate
backend = Aer.get_backend("aer_simulator")
tqc = transpile(qc, backend)
result = backend.run(tqc, shots=1024).result()
counts = result.get_counts(tqc)

print("Measurement Results:")
print(counts)

plot_histogram(counts)
plt.show()
