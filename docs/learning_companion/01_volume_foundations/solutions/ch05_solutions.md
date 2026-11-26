# Solutions to Chapter 5 exercises

---

**5.1** $-|+\rangle = e^{i\pi}|+\rangle$ differs from $|+\rangle$ only by a global factor of modulus 1, so every measurement
gives the same probabilities: same physical state. $|-\rangle$ differs from $|+\rangle$ by the sign of *one* component
(a relative phase); the two are orthogonal, and an X-basis measurement distinguishes them with certainty.

**5.2** (Model answer.) "A majority vote needs the values of the copies, but measuring a qubit forces it into
$|0\rangle$ or $|1\rangle$ and erases the amplitudes $\alpha$ and $\beta$ that we are trying to protect. Worse, we cannot make
the copies in the first place, because unknown quantum states cannot be cloned. Quantum codes therefore spread
the qubit over an entangled state and measure only parities, like 'do the first two qubits agree?', which have the
same answer for every encoded state and so reveal the error without revealing the data."

**5.3** $\frac{1}{\sqrt2}(|00\rangle + |01\rangle) = |0\rangle\otimes\frac{1}{\sqrt2}(|0\rangle+|1\rangle) = |0\rangle|+\rangle$: a product
state, not entangled. (Two-qubit test of QFF P3 §1.1: amplitudes $a, b, c, d = \frac{1}{\sqrt2}, \frac{1}{\sqrt2}, 0, 0$;
$ad = 0 = bc$.)

**5.4** Qubit 0 in $|+\rangle$, qubit 1 in $|1\rangle$.
Repository (index $2q_0 + q_1$): non-zero where $q_1 = 1$: indices 1 and 3 →
$(0, \tfrac{1}{\sqrt2}, 0, \tfrac{1}{\sqrt2})^T$, which is `np.kron(plus, one)`.
Qiskit (index $q_0 + 2q_1$): non-zero at indices 2 and 3 → $(0, 0, \tfrac{1}{\sqrt2}, \tfrac{1}{\sqrt2})^T$.

**5.5** Qubit 2 is 1 in $|011\rangle$ and $|101\rangle$: $P = \frac14 + \frac12 = \frac34$. Afterwards, keep those terms and divide
by $\sqrt{3/4} = \frac{\sqrt3}{2}$: $\frac{1}{\sqrt3}|011\rangle + \sqrt{\frac23}\,|101\rangle$. (Check: $\frac13 + \frac23 = 1$.)

**5.6** Suppose $\alpha|000\rangle + \beta|111\rangle = (a_0|0\rangle+a_1|1\rangle)(b_0|0\rangle+b_1|1\rangle)(c_0|0\rangle+c_1|1\rangle)$. The
$|000\rangle$ coefficient is $a_0b_0c_0 = \alpha \ne 0$, so $a_0, b_0, c_0 \ne 0$. The $|111\rangle$ coefficient is $a_1b_1c_1 = \beta \ne 0$,
so $a_1, b_1, c_1 \ne 0$. Then the $|001\rangle$ coefficient $a_0b_0c_1 \ne 0$, but in the state it is 0. Contradiction; the
state is entangled.

**5.7** Expected output: repository index 2; Stim default index 1; Stim `endian="big"` index 2 (as verified by
`verification/verify_ch05.py`). If yours differs, check that you called `set_num_qubits(2)` or used two
qubits, otherwise Stim's state may have only one qubit.

**5.8** It appends two helper qubits (3 and 4), applies CNOTs from data qubits 0 and 1 onto helper 3 and from 1 and
2 onto helper 4, and then measures **only the helpers** (`sv.measure(full, 3, rng)`, `sv.measure(full, 4, rng)`). The
data qubits 0–2 are never measured. Each helper ends up holding a parity of two data qubits, which is the same
for $|000\rangle$ and $|111\rangle$, so the measurement does not collapse the encoded superposition (§D.8). Chapter 8
explains this circuit in detail.

**5.9** Your own code. What you should find: (a) the frequency of 1 is within its Wilson interval of $|\beta|^2$
most of the time; (b) every shot gives parity $+1$, because $|000\rangle$ and $|111\rangle$ both have $q_0 \oplus q_1 = 0$;
(c) the state after a parity measurement equals the state before. Three sentences: the parity of qubits 0 and 1
has a definite value on every encoded state, so measuring it is certain and leaves the state untouched; an error
on one qubit changes that parity without our ever learning $\alpha$ or $\beta$; therefore parities can be measured
repeatedly to watch for errors while the logical qubit survives.
