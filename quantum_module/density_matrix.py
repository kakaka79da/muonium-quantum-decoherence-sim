from __future__ import annotations

import numpy as np

TWO_PI = 2.0 * np.pi


# 한국어 메모:
# 물리적으로 양의 준정부호를 보장하기 위해 오프대각 원소에 1/2 계수를 포함한다.
def coherence_factor(t: np.ndarray, T_phi: float, sigma_phi: float) -> np.ndarray:
    return np.exp(-t / T_phi) * np.exp(-(sigma_phi**2))


def gravitational_phase_shift(t: np.ndarray, g: float, d: float) -> np.ndarray:
    y = 0.5 * g * (t**2)
    return TWO_PI * (y / d)


def density_matrix(phi: np.ndarray, gamma: np.ndarray) -> np.ndarray:
    off = 0.5 * gamma * np.exp(1j * phi)
    n = len(phi)
    rho = np.zeros((n, 2, 2), dtype=np.complex128)
    rho[:, 0, 0] = 0.5
    rho[:, 1, 1] = 0.5
    rho[:, 0, 1] = off
    rho[:, 1, 0] = np.conjugate(off)
    return rho


def projector_x(x: np.ndarray, d: float) -> np.ndarray:
    kx = TWO_PI * x / d
    psi = np.stack([np.ones_like(kx), np.exp(1j * kx)], axis=1) / np.sqrt(2.0)
    # Pi_x = |x><x|
    return np.einsum("ni,nj->nij", psi, np.conjugate(psi))


def intensity_from_density(rho: np.ndarray, x: np.ndarray, d: float) -> np.ndarray:
    pi_x = projector_x(x, d)
    # 여러 x 위치에 대해 Tr(rho * Pi_x)
    # 결과 shape: (n_particles, n_x)
    val = np.einsum("aij,bij->ab", rho, pi_x)
    return np.real(val)


def trace_of_density(rho: np.ndarray) -> np.ndarray:
    return np.real(np.trace(rho, axis1=1, axis2=2))


def min_eigenvalue(rho: np.ndarray) -> np.ndarray:
    eigs = np.linalg.eigvalsh(rho)
    return np.min(np.real(eigs), axis=1)
