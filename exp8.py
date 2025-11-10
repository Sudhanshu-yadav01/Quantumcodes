# exp8_deutsch_jozsa.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

# ----- Oracles -----
# Constant example: f(x)=0  (no-op)
def constant_oracle(n: int):
    oracle = QuantumCircuit(n + 1, name="Oracle(constant)")
    return oracle.to_gate()

# Balanced example: f(x)=x1 XOR x2 XOR ... XOR xn (CNOT each input into ancilla)
def balanced_oracle(n: int):
    oracle = QuantumCircuit(n + 1, name="Oracle(balanced)")
    for qubit in range(n):
        oracle.cx(qubit, n)
    return oracle.to_gate()

# Problem size
n = 2

# Choose oracle
# oracle = constant_oracle(n)
oracle = balanced_oracle(n)   # <- switch to constant_oracle(n) for constant case

# ----- Deutsch–Jozsa circuit -----
qc = QuantumCircuit(n + 1, n)

# 1) Initialize ancilla to |1> and apply H to all qubits
qc.x(n)
qc.h(range(n + 1))

# 2) Apply oracle U_f
qc.append(oracle, list(range(n + 1)))

# 3) Apply H to the n input qubits
qc.h(range(n))

# 4) Measure input qubits
qc.measure(range(n), range(n))

print("Quantum Circuit:")
print(qc.draw())

# ----- Simulate -----
backend = Aer.get_backend("aer_simulator")
tqc = transpile(qc, backend)
result = backend.run(tqc, shots=1024).result()
counts = result.get_counts(tqc)

print("Measurement Results:")
print(counts)

# Optional: quick interpretation
if '0'*n in counts and len(counts) == 1:
    print("Decision: CONSTANT function (all zeros).")
else:
    print("Decision: BALANCED function (non-zero pattern).")

