import numpy as np
import pandas as pd

from quantum_module.config import (
    AppConfig,
    BeamConfig,
    PathsConfig,
    SimulationConfig,
    SweepConfig,
    VisualizationConfig,
)
from quantum_module.simulation import fringe_visibility, run_all_surfaces, simulate_profile


def _fake_beam(n=2000):
    rng = np.random.default_rng(10)
    return pd.DataFrame(
        {
            "event_id": np.arange(n),
            "energy_mev": rng.normal(0.15, 0.02, n),
            "velocity_mps": rng.normal(8.0e3, 800.0, n),
            "dir_x": rng.normal(0.0, 1e-3, n),
            "dir_y": rng.normal(0.0, 1e-3, n),
            "dir_z": np.clip(rng.normal(1.0, 1e-4, n), 0.99, 1.0),
            "tof_s": np.clip(rng.normal(1.2e-6, 0.2e-6, n), 0.2e-6, 4e-6),
            "decay_flag": rng.integers(0, 2, n),
            "survival_prob": rng.uniform(0.1, 1.0, n),
        }
    )


def test_simulate_profile_shape():
    beam = _fake_beam(1000)
    sim = SimulationConfig(N=600, x_points=111)
    res = simulate_profile(beam, sim)
    assert res.intensity.shape == (111,)
    assert np.all(np.isfinite(res.intensity))


def test_visibility_range():
    beam = _fake_beam(1000)
    sim = SimulationConfig(N=600, x_points=111)
    res = simulate_profile(beam, sim)
    v = fringe_visibility(res.intensity)
    assert 0.0 <= v <= 1.0


def test_run_all_surfaces_shapes():
    beam = _fake_beam(1200)
    cfg = AppConfig(
        beam=BeamConfig(),
        paths=PathsConfig(),
        simulation=SimulationConfig(N=800, x_points=90),
        sweeps=SweepConfig(
            d_values=[1e-7],
            L_values=[0.005],
            T_phi_values=[2e-6, 8e-6],
            sigma_phi_values=[0.0, 0.2],
            N_values=[500],
        ),
        visualization=VisualizationConfig(),
    )
    out = run_all_surfaces(beam, cfg)
    assert out.surface_tphi.shape == (2, 90)
    assert out.surface_sigma.shape == (2, 90)
    assert out.surface_time.shape[1] == 90
