import numpy as np

from quantum_module.density_matrix import (
    coherence_factor,
    density_matrix,
    gravitational_phase_shift,
    min_eigenvalue,
    trace_of_density,
)


def test_phase_shift_formula():
    t = np.array([1.0e-6])
    g = 9.81
    d = 1.0e-7
    phi = gravitational_phase_shift(t=t, g=g, d=d)
    expected = 2.0 * np.pi * (0.5 * g * t[0] ** 2 / d)
    assert np.isclose(phi[0], expected)


def test_density_trace_is_one():
    phi = np.array([0.2, 0.4, 0.6])
    gamma = np.array([0.9, 0.7, 0.1])
    rho = density_matrix(phi=phi, gamma=gamma)
    tr = trace_of_density(rho)
    assert np.allclose(tr, 1.0)


def test_density_is_positive_semidefinite():
    phi = np.array([0.1, 0.3, 1.1, 2.3])
    gamma = np.array([1.0, 0.8, 0.4, 0.0])
    rho = density_matrix(phi=phi, gamma=gamma)
    min_ev = min_eigenvalue(rho)
    assert np.all(min_ev >= -1e-12)


def test_decoherence_limit_behavior():
    t = np.array([2.0e-6])

    # no decoherence limit
    gamma_hi = coherence_factor(t=t, T_phi=1.0e9, sigma_phi=0.0)
    # full decoherence limit
    gamma_lo = coherence_factor(t=t, T_phi=1.0e-9, sigma_phi=2.0)

    assert gamma_hi[0] > 0.99
    assert gamma_lo[0] < 1e-6
