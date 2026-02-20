from __future__ import annotations

from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

import yaml


@dataclass
class BeamConfig:
    auto_generate: bool = True
    n_particles: int = 40000
    mean_energy_mev: float = 0.15
    sigma_energy_mev: float = 0.03
    divergence_mrad: float = 1.0
    L: float = 0.005
    tau_us: float = 2.2
    seed: int = 42


@dataclass
class PathsConfig:
    beam_csv: str = "geant4_output/beam_data.csv"
    output_dir: str = "outputs"


@dataclass
class SimulationConfig:
    seed: int = 1234
    g: float = 9.81
    tau: float = 2.2e-6
    d: float = 1.0e-7
    L: float = 0.005
    T_phi: float = 8.0e-6
    sigma_phi: float = 0.12
    N: int = 20000
    x_min: float = -6.0e-7
    x_max: float = 6.0e-7
    x_points: int = 280


@dataclass
class SweepConfig:
    d_values: list[float]
    L_values: list[float]
    T_phi_values: list[float]
    sigma_phi_values: list[float]
    N_values: list[int]


@dataclass
class VisualizationConfig:
    geometry_samples: int = 180
    geometry_vertical_scale: float = 4.0e5
    gif_frames: int = 28


@dataclass
class AppConfig:
    beam: BeamConfig
    paths: PathsConfig
    simulation: SimulationConfig
    sweeps: SweepConfig
    visualization: VisualizationConfig


def _load_section(cls: type[Any], payload: dict[str, Any]) -> Any:
    kwargs = {}
    for f in fields(cls):
        if f.name in payload:
            kwargs[f.name] = payload[f.name]
    return cls(**kwargs)


def load_config(path: str | Path) -> AppConfig:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}

    beam = _load_section(BeamConfig, raw.get("beam", {}))
    paths = _load_section(PathsConfig, raw.get("paths", {}))
    simulation = _load_section(SimulationConfig, raw.get("simulation", {}))
    visualization = _load_section(VisualizationConfig, raw.get("visualization", {}))

    sweeps_payload = raw.get("sweeps", {})
    sweeps = SweepConfig(
        d_values=sweeps_payload.get("d_values", [8.0e-8, 1.0e-7, 1.2e-7]),
        L_values=sweeps_payload.get("L_values", [0.003, 0.005, 0.007]),
        T_phi_values=sweeps_payload.get(
            "T_phi_values", [1.0e-6, 2.0e-6, 4.0e-6, 8.0e-6, 12.0e-6, 20.0e-6]
        ),
        sigma_phi_values=sweeps_payload.get("sigma_phi_values", [0.0, 0.08, 0.16, 0.24, 0.35]),
        N_values=sweeps_payload.get("N_values", [5000, 10000, 20000]),
    )

    return AppConfig(
        beam=beam,
        paths=paths,
        simulation=simulation,
        sweeps=sweeps,
        visualization=visualization,
    )
