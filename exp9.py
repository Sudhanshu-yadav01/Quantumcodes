# exp9_rng.py
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

def build_rng_circuit(n_qubits: int = 16) -> QuantumCircuit:
    """
    Create a 16-qubit QRNG circuit:
      1) Start |0...0>
      2) Apply H to all qubits -> uniform superposition over 2^n states
      3) Measure all qubits -> truly random n-bit outcome (on an ideal simulator)
    """
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(range(n_qubits))
    qc.measure(range(n_qubits), range(n_qubits))
    return qc

def get_random_bits(n_qubits: int = 16) -> str:
    """Return a single n-bit random string (one shot)."""
    qc = build_rng_circuit(n_qubits)
    backend = Aer.get_backend("aer_simulator")
    tqc = transpile(qc, backend)
    result = backend.run(tqc, shots=1).result()
    counts = result.get_counts(tqc)  # e.g., {'0101...': 1}
    # Extract the only key
    bitstring = next(iter(counts.keys()))
    # Qiskit returns bitstrings little-endian by default: c[0] is least-significant.
    # If you want MSB-first (human-friendly), reverse the string:
    return bitstring[::-1]

def sample_many(n_qubits: int = 16, shots: int = 32):
    """Return a dict of counts for many samples, and also the list of samples in MSB-first order."""
    qc = build_rng_circuit(n_qubits)
    backend = Aer.get_backend("aer_simulator")
    tqc = transpile(qc, backend)
    result = backend.run(tqc, shots=shots).result()
    counts = result.get_counts(tqc)
    # Expand into a list of observed samples (MSB-first)
    samples = []
    for bitstring, cnt in counts.items():
        samples.extend([bitstring[::-1]] * cnt)
    return counts, samples

if __name__ == "__main__":
    N = 16

    # --- Single random 16-bit number ---
    rnd = get_random_bits(N)
    print(f"Single {N}-bit random number (MSB-first): {rnd}")

    # --- Batch mode (e.g., 64 samples) ---
    counts, samples = sample_many(N, shots=64)
    print(f"\nTook 64 samples. First 5 (MSB-first): {samples[:5]}")
    print(f"Unique outcomes observed: {len(counts)}")

    # --- Optional: show histogram (comment out if you don't need a plot) ---
    plot_histogram(counts, title=f"QRNG {N}-qubit distribution (64 shots)")
    plt.show()
