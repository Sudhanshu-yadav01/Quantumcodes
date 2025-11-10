# exp7_deutsch.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

# ----- Oracles -----
# Constant function example: f(x)=0 (identity)  -> returns a Gate
def constant_oracle():
    oracle = QuantumCircuit(2, name="Oracle(constant)")
    return oracle.to_gate()

# Balanced function example: f(x)=x -> CNOT
def balanced_oracle():
    oracle = QuantumCircuit(2, name="Oracle(balanced)")
    oracle.cx(0, 1)
    return oracle.to_gate()

# Choose which oracle to test:
# oracle = constant_oracle()
oracle = balanced_oracle()   # <- change to constant_oracle() to test constant

# ----- Deutsch circuit -----
qc = QuantumCircuit(2, 1)

# 1) Initialize |1> on the second (ancilla) qubit and put both into superposition
qc.x(1)
qc.h([0, 1])

# 2) Apply oracle U_f
qc.append(oracle, [0, 1])

# 3) Interfere on the first qubit
qc.h(0)

# 4) Measure the first qubit
qc.measure(0, 0)

print("Quantum Circuit:")
print(qc.draw())

# ----- Simulate -----
backend = Aer.get_backend("aer_simulator")
tqc = transpile(qc, backend)
result = backend.run(tqc, shots=1024).result()
counts = result.get_counts(tqc)

print("Measurement Results:")
print(counts)
