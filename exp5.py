# exp5_shor_modern.py
# Runs on: Python 3.9, qiskit==2.2.2, qiskit-aer==0.17.2

import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from typing import Optional
import numpy as np
from math import gcd
from fractions import Fraction

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFT
from qiskit.quantum_info import Operator
from qiskit_aer import Aer


def _modmul_permutation_matrix(a: int, N: int, n_work: int) -> np.ndarray:
    """
    Build a permutation matrix U over dimension 2^n_work such that:
      - For 0 <= y < N:      U |y> = |(a * y) mod N>
      - For N <= y < 2^n:    U |y> = |y>
    This ensures U is bijective (unitary) on the whole 2^n space.
    """
    dim = 1 << n_work
    U = np.zeros((dim, dim), dtype=complex)
    for y in range(dim):
        if y < N:
            y_out = (a * y) % N
        else:
            y_out = y  # leave states outside the modular subspace untouched
        U[y_out, y] = 1.0
    return U


def _modmul_unitary(a: int, N: int, n_work: int) -> Operator:
    """Unitary implementing |y> -> |(a*y) mod N> on 0..N-1 and identity on the rest."""
    U = _modmul_permutation_matrix(a % N, N, n_work)
    return Operator(U)


def _phase_to_r(phase: float, max_den: int = 1 << 12) -> Optional[int]:
    """Recover candidate order r from a measured phase using continued fractions."""
    frac = Fraction(phase).limit_denominator(max_den)
    return frac.denominator


def _order_finding_once(N: int, t_count: int, n_work: int, rng=np.random.default_rng()):
    """
    Perform one order-finding attempt:
      - choose random a, gcd(a,N)=1 (else trivial factor found)
      - build controlled-U^(2^k) using permutation unitaries
      - run QPE to estimate phase ≈ s/r, recover r
      - return (p, q, a, r) or (None, None, a, r) on failure to factor
    """
    # choose 'a' (coprime), early exit if gcd gives factor
    while True:
        a = int(rng.integers(2, N))
        g = gcd(a, N)
        if g == 1:
            break
        return g, N // g, a, 1  # trivial factor

    # build powers U^(2^k)
    U = _modmul_unitary(a, N, n_work)  # U_a
    powers = [U]
    for _ in range(1, t_count):
        powers.append(powers[-1] @ powers[-1])  # square

    # counting qubits then work qubits
    qc = QuantumCircuit(t_count + n_work, t_count)
    counting = list(range(t_count))
    work = list(range(t_count, t_count + n_work))

    # set work register to |1>
    qc.x(work[0])

    # put counting into superposition
    qc.h(counting)

    # controlled powers
    for k in range(t_count):
        U_pow_gate = powers[k].to_instruction().control(1)
        qc.append(U_pow_gate, [counting[k]] + work)

    # inverse QFT on counting (no swaps needed for measurement)
    qc.append(QFT(num_qubits=t_count, inverse=True, do_swaps=False), counting)

    # measure counting
    qc.measure(counting, range(t_count))

    # simulate
    backend = Aer.get_backend("aer_simulator")
    tqc = transpile(qc, backend)
    shots = 4096
    result = backend.run(tqc, shots=shots).result()
    counts = result.get_counts(tqc)

    # take the most frequent bitstring
    bitstr, _ = max(counts.items(), key=lambda kv: kv[1])
    m = int(bitstr, 2)
    phase = m / (1 << t_count)

    # candidate r
    r = _phase_to_r(phase)
    if r is None or r % 2 == 1:
        return None, None, a, r

    xr2 = pow(a, r // 2, N)
    if xr2 == 1 or xr2 == N - 1:
        return None, None, a, r

    p = gcd(xr2 - 1, N)
    q = gcd(xr2 + 1, N)
    if p * q == N and 1 < p < N and 1 < q < N:
        return p, q, a, r

    return None, None, a, r


if __name__ == "__main__":
    N = 15
    # t_count: counting precision; n_work: work qubits (2^n_work > N)
    t_count = 6
    n_work = 4

    for attempt in range(10):
        p, q, a, r = _order_finding_once(N=N, t_count=t_count, n_work=n_work)
        if p and q:
            print(f"[OK] Factors of {N}: {p} and {q}  (a={a}, r={r})")
            break
        else:
            print(f"[retry] a={a}, r={r}")
    else:
        print("[fail] Increase t_count or attempts and try again.")
