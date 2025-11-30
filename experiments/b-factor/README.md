# Relationship Between B‑Factors and RMSF

This document summarizes the relationship between crystallographic B‑factors (temperature factors) and root mean‑square fluctuations (RMSF), following Eq. (1) of:
https://pmc.ncbi.nlm.nih.gov/articles/PMC2830444/

---

## 1. Standard Debye–Waller relation

The isotropic crystallographic B‑factor is related to the atomic mean‑square displacement (MSD):

$$
B = 8\pi^2 \langle u^2\rangle
$$

Where:

- `B` = isotropic B‑factor (Å²)
- `⟨u²⟩` = mean‑square displacement (Å²)

---

## 2. RMSF from B‑factors (Eq. 1)

From the isotropic assumption and Gaussian displacements:

$$
\langle u^2\rangle = \langle x^2+y^2+z^2\rangle = 3\langle x^2\rangle
$$

RMSF is defined as $\sqrt{\langle x^2\rangle}$, so:

$$
\mathrm{RMSF}_i^2 = \frac{3\,B_i}{8\pi^2}
\quad\text{or}\quad
\mathrm{RMSF}_i = \sqrt{\frac{3\,B_i}{8\pi^2}}.
$$

---

## 3. Interpretation

Higher B‑factor → higher RMSF → greater atomic flexibility.

Approximate categories:

- Low B (0–20 Å²): rigid atoms
- Medium B (20–60 Å²): moderately flexible
- High B (>60 Å²): highly flexible or disordered
- Very high B (>100 Å²): poorly resolved/mobile/solvent‑exposed

---

## 4. Examples

PCC‑2a
- `avgB = 7.7459 Å²` → `RMSF ≈ sqrt(3*7.7459/(8π²)) ≈ 0.54 Å`
- `maxB = 27.48 Å²`  → `RMSF ≈ 1.02 Å`

MTC1
- `avgB = 6.915710402800974 Å²` → `RMSF ≈ 0.51 Å`
- `maxB = 10.01173 Å²`          → `RMSF ≈ 0.62 Å`

Cu‑MOC
- `avgB = 5.984558301635936 Å²` → `RMSF ≈ 0.48 Å`
- `maxB = 12.71205 Å²`          → `RMSF ≈ 0.70 Å`

---

## 5. Primary references

- https://en.wikipedia.org/wiki/Debye%E2%80%93Waller_factor
- https://pmc.ncbi.nlm.nih.gov/articles/PMC2830444/
