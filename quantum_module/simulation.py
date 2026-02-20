from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from .config import AppConfig, SimulationConfig
from .density_matrix import (
    coherence_factor,
    density_matrix,
    gravitational_phase_shift,
    intensity_from_density,
)


@dataclass
class CoreResult:
    x: np.ndarray
    intensity: np.ndarray
    beam: pd.DataFrame
    gamma: np.ndarray
    phi_total: np.ndarray
    weights: np.ndarray


@dataclass
class SweepResult:
    tphi_grid: np.ndarray
    sigma_grid: np.ndarray
    surface_tphi: np.ndarray
    surface_sigma: np.ndarray
    t_axis: np.ndarray
    surface_time: np.ndarray
    visibility_vs_tphi: pd.DataFrame
    limits_df: pd.DataFrame


def _default_beam_executable(repo_root: Path) -> Path:
    return repo_root / "geant4_module" / "build" / "muonium_beam_sim"


def ensure_beam_csv(cfg: AppConfig, repo_root: Path) -> Path:
    beam_csv = repo_root / cfg.paths.beam_csv
    if beam_csv.exists():
        return beam_csv

    if not cfg.beam.auto_generate:
        raise FileNotFoundError(f"Beam CSV not found: {beam_csv}")

    build_dir = repo_root / "geant4_module" / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    cmake_config = ["cmake", "-S", str(repo_root / "geant4_module"), "-B", str(build_dir)]
    cmake_build = ["cmake", "--build", str(build_dir), "--config", "Release"]

    subprocess.run(cmake_config, check=True)
    subprocess.run(cmake_build, check=True)

    exe = _default_beam_executable(repo_root)
    cmd = [
        str(exe),
        "--output",
        str(beam_csv),
        "--N",
        str(cfg.beam.n_particles),
        "--mean-energy-mev",
        str(cfg.beam.mean_energy_mev),
        "--sigma-energy-mev",
        str(cfg.beam.sigma_energy_mev),
        "--divergence-mrad",
        str(cfg.beam.divergence_mrad),
        "--L",
        str(cfg.beam.L),
        "--tau-us",
        str(cfg.beam.tau_us),
        "--seed",
        str(cfg.beam.seed),
    ]
    subprocess.run(cmd, check=True)

    return beam_csv


def _sample_beam(beam_df: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    n_eff = min(n, len(beam_df))
    return beam_df.sample(n=n_eff, random_state=seed).reset_index(drop=True)


def simulate_profile(beam_df: pd.DataFrame, sim: SimulationConfig) -> CoreResult:
    rng = np.random.default_rng(sim.seed)
    beam = _sample_beam(beam_df, sim.N, sim.seed)

    t = beam["tof_s"].to_numpy()
    decay_flag = beam["decay_flag"].to_numpy().astype(float)
    survival_prob = beam["survival_prob"].to_numpy()

    x = np.linspace(sim.x_min, sim.x_max, sim.x_points)

    phi_g = gravitational_phase_shift(t=t, g=sim.g, d=sim.d)
    phase_noise = rng.normal(0.0, sim.sigma_phi, size=len(beam))
    phi_total = phi_g + phase_noise

    gamma = coherence_factor(t=t, T_phi=sim.T_phi, sigma_phi=sim.sigma_phi)
    rho = density_matrix(phi=phi_total, gamma=gamma)

    # decay_flag=1 이벤트는 검출에 기여하지 않도록 가중치 0 처리
    weights = survival_prob * (1.0 - decay_flag)
    weights = np.clip(weights, 0.0, None)

    particle_I = intensity_from_density(rho=rho, x=x, d=sim.d)
    denom = np.sum(weights)
    if denom < 1.0e-12:
        intensity = np.mean(particle_I, axis=0)
    else:
        intensity = np.average(particle_I, axis=0, weights=weights)

    return CoreResult(
        x=x,
        intensity=intensity,
        beam=beam,
        gamma=gamma,
        phi_total=phi_total,
        weights=weights,
    )


def fringe_visibility(intensity: np.ndarray) -> float:
    i_max = float(np.max(intensity))
    i_min = float(np.min(intensity))
    denom = i_max + i_min
    if denom <= 0:
        return 0.0
    return (i_max - i_min) / denom


def run_all_surfaces(beam_df: pd.DataFrame, cfg: AppConfig) -> SweepResult:
    sim = cfg.simulation

    tphi_grid = np.array(cfg.sweeps.T_phi_values, dtype=float)
    sigma_grid = np.array(cfg.sweeps.sigma_phi_values, dtype=float)

    surface_tphi = np.zeros((len(tphi_grid), sim.x_points), dtype=float)
    vis_rows = []

    for i, tphi in enumerate(tphi_grid):
        sim_i = replace(sim, T_phi=float(tphi), seed=sim.seed + i)
        res = simulate_profile(beam_df, sim_i)
        surface_tphi[i, :] = res.intensity
        vis_rows.append({"T_phi": float(tphi), "visibility": fringe_visibility(res.intensity)})

    surface_sigma = np.zeros((len(sigma_grid), sim.x_points), dtype=float)
    for i, sig in enumerate(sigma_grid):
        sim_i = replace(sim, sigma_phi=float(sig), seed=sim.seed + 100 + i)
        res = simulate_profile(beam_df, sim_i)
        surface_sigma[i, :] = res.intensity

    t_axis = np.linspace(
        float(beam_df["tof_s"].quantile(0.02)),
        float(beam_df["tof_s"].quantile(0.98)),
        80,
    )
    x = np.linspace(sim.x_min, sim.x_max, sim.x_points)
    surface_time = np.zeros((len(t_axis), sim.x_points), dtype=float)

    for i, t in enumerate(t_axis):
        phi = gravitational_phase_shift(np.array([t]), g=sim.g, d=sim.d)[0]
        gamma = coherence_factor(np.array([t]), T_phi=sim.T_phi, sigma_phi=sim.sigma_phi)[0]
        rho = density_matrix(phi=np.array([phi]), gamma=np.array([gamma]))
        surface_time[i, :] = intensity_from_density(rho=rho, x=x, d=sim.d)[0, :]

    vis_df = pd.DataFrame(vis_rows)

    # ln(V) ≈ a + b*(1/T_phi) 근사 피팅 -> effective decoherence slope
    fit_df = vis_df[vis_df["visibility"] > 1.0e-9].copy()
    fit_df["inv_T_phi"] = 1.0 / fit_df["T_phi"]
    fit_df["log_vis"] = np.log(fit_df["visibility"])

    if len(fit_df) >= 2:
        b, a = np.polyfit(fit_df["inv_T_phi"], fit_df["log_vis"], 1)
    else:
        a, b = 0.0, 0.0

    vis_df["fit_a"] = a
    vis_df["fit_b"] = b
    vis_df["visibility_fit"] = np.exp(a + b * (1.0 / vis_df["T_phi"]))
    vis_df["effective_decoherence_rate"] = -b

    no_dec = simulate_profile(
        beam_df,
        replace(sim, T_phi=1.0e9, sigma_phi=0.0, seed=sim.seed + 700),
    )
    full_dec = simulate_profile(
        beam_df,
        replace(sim, T_phi=1.0e-9, sigma_phi=2.0, seed=sim.seed + 701),
    )
    limits_df = pd.DataFrame(
        [
            {
                "case": "no_decoherence",
                "T_phi": 1.0e9,
                "sigma_phi": 0.0,
                "visibility": fringe_visibility(no_dec.intensity),
            },
            {
                "case": "full_decoherence",
                "T_phi": 1.0e-9,
                "sigma_phi": 2.0,
                "visibility": fringe_visibility(full_dec.intensity),
            },
        ]
    )

    return SweepResult(
        tphi_grid=tphi_grid,
        sigma_grid=sigma_grid,
        surface_tphi=surface_tphi,
        surface_sigma=surface_sigma,
        t_axis=t_axis,
        surface_time=surface_time,
        visibility_vs_tphi=vis_df,
        limits_df=limits_df,
    )


def write_summary_json(path: Path, cfg: AppConfig, core: CoreResult, sweep: SweepResult) -> None:
    payload = {
        "config": asdict(cfg),
        "core": {
            "n_used": int(len(core.beam)),
            "mean_tof": float(np.mean(core.beam["tof_s"])),
            "mean_survival_prob": float(np.mean(core.beam["survival_prob"])),
            "decay_fraction": float(np.mean(core.beam["decay_flag"])),
            "fringe_visibility": fringe_visibility(core.intensity),
        },
        "fit": {
            "effective_decoherence_rate": float(
                sweep.visibility_vs_tphi["effective_decoherence_rate"].iloc[0]
            ),
            "fit_a": float(sweep.visibility_vs_tphi["fit_a"].iloc[0]),
            "fit_b": float(sweep.visibility_vs_tphi["fit_b"].iloc[0]),
        },
        "limits": sweep.limits_df.to_dict(orient="records"),
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
