from __future__ import annotations

from pathlib import Path

import imageio.v2 as imageio
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .config import AppConfig
from .simulation import CoreResult, SweepResult, fringe_visibility, simulate_profile

matplotlib.use("Agg")


def save_geometry_3d_html(cfg: AppConfig, core: CoreResult, output_path: Path) -> None:
    sim = cfg.simulation
    vis = cfg.visualization
    beam = core.beam

    rng = np.random.default_rng(sim.seed + 900)
    n = min(vis.geometry_samples, len(beam))
    idx = rng.choice(len(beam), size=n, replace=False)

    z_planes = np.array([0.0, sim.L, 2.0 * sim.L])
    x_span = max(abs(sim.x_min), abs(sim.x_max)) * 1.3
    y_span = max(2.0e-6, 2.0 * (0.5 * sim.g * (np.max(beam["tof_s"]) ** 2)))

    fig = go.Figure()

    xgrid = np.linspace(-x_span, x_span, 10)
    ygrid = np.linspace(-y_span, y_span, 10)
    xx, yy = np.meshgrid(xgrid, ygrid)

    for i, z0 in enumerate(z_planes, start=1):
        zz = np.full_like(xx, z0)
        fig.add_trace(
            go.Surface(
                x=xx * 1e3,
                y=yy * vis.geometry_vertical_scale * 1e3,
                z=zz * 1e3,
                opacity=0.2,
                showscale=False,
                colorscale=[[0, "#7ab6ff"], [1, "#7ab6ff"]],
                name=f"G{i}",
            )
        )

    for j in idx:
        row = beam.iloc[int(j)]
        v = float(row["velocity_mps"])
        dx = float(row["dir_x"])
        dy = float(row["dir_y"])
        dz = max(1.0e-3, float(row["dir_z"]))

        z = z_planes
        t = z / (v * dz)
        x = dx * z
        y = dy * z - 0.5 * sim.g * (t**2)
        phi = 2.0 * np.pi * ((0.5 * sim.g * (t**2)) / sim.d)

        fig.add_trace(
            go.Scatter3d(
                x=x * 1e3,
                y=y * vis.geometry_vertical_scale * 1e3,
                z=z * 1e3,
                mode="lines+markers",
                marker={
                    "size": 2,
                    "color": phi,
                    "colorscale": "Turbo",
                    "showscale": False,
                },
                line={"color": "rgba(80,80,80,0.35)", "width": 2},
                showlegend=False,
            )
        )

    fig.update_layout(
        title="3D Muonium Geometry + Phase Accumulation (toy)",
        scene={
            "xaxis_title": "x (mm)",
            "yaxis_title": "y (mm, scaled)",
            "zaxis_title": "z (mm)",
            "camera": {"eye": {"x": 1.4, "y": 1.3, "z": 0.8}},
        },
        margin={"l": 0, "r": 0, "b": 0, "t": 35},
    )
    fig.write_html(str(output_path), include_plotlyjs="cdn")


def save_interference_surface_html(
    cfg: AppConfig,
    core: CoreResult,
    sweep: SweepResult,
    output_path: Path,
) -> None:
    x_nm = core.x * 1e9
    tphi_us = sweep.tphi_grid * 1e6

    fig = go.Figure(
        data=[
            go.Surface(
                x=x_nm,
                y=tphi_us,
                z=sweep.surface_tphi,
                colorscale="Viridis",
                colorbar={"title": "I (a.u.)"},
            )
        ]
    )
    fig.update_layout(
        title="I(x, T_phi) surface",
        scene={
            "xaxis_title": "x (nm)",
            "yaxis_title": "T_phi (µs)",
            "zaxis_title": "Intensity",
        },
        margin={"l": 0, "r": 0, "b": 0, "t": 35},
    )
    fig.write_html(str(output_path), include_plotlyjs="cdn")


def save_decoherence_surface_html(
    cfg: AppConfig,
    core: CoreResult,
    sweep: SweepResult,
    output_path: Path,
) -> None:
    x_nm = core.x * 1e9

    fig = make_subplots(
        rows=1,
        cols=2,
        specs=[[{"type": "surface"}, {"type": "surface"}]],
        subplot_titles=("I(x, sigma_phi)", "I(x, t)"),
    )

    fig.add_trace(
        go.Surface(
            x=x_nm,
            y=sweep.sigma_grid,
            z=sweep.surface_sigma,
            colorscale="Plasma",
            showscale=False,
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Surface(
            x=x_nm,
            y=sweep.t_axis * 1e6,
            z=sweep.surface_time,
            colorscale="Cividis",
            showscale=False,
        ),
        row=1,
        col=2,
    )

    fig.update_layout(
        title="Decoherence surfaces",
        scene={
            "xaxis_title": "x (nm)",
            "yaxis_title": "sigma_phi",
            "zaxis_title": "Intensity",
        },
        scene2={
            "xaxis_title": "x (nm)",
            "yaxis_title": "t (µs)",
            "zaxis_title": "Intensity",
        },
        margin={"l": 0, "r": 0, "b": 0, "t": 35},
    )
    fig.write_html(str(output_path), include_plotlyjs="cdn")


def save_fringe_decay_gif(cfg: AppConfig, beam_df, output_path: Path) -> None:
    sim = cfg.simulation
    frames = []

    tphi_values = np.geomspace(0.2e-6, 20e-6, cfg.visualization.gif_frames)

    for i, tphi in enumerate(tphi_values):
        sim_i = sim
        sim_i = type(sim)(**{**sim.__dict__, "T_phi": float(tphi), "seed": sim.seed + 3000 + i})
        core_i = simulate_profile(beam_df, sim_i)

        fig, ax = plt.subplots(figsize=(7.4, 4.0), dpi=140)
        ax.plot(core_i.x * 1e9, core_i.intensity, color="navy", lw=1.7)
        ax.set_title(
            "Fringe decay with decoherence "
            f"(T_phi={tphi * 1e6:.2f} µs, V={fringe_visibility(core_i.intensity):.3f})"
        )
        ax.set_xlabel("x (nm)")
        ax.set_ylabel("I(x)")
        ax.grid(alpha=0.3, linestyle="--")
        fig.tight_layout()

        tmp = output_path.with_suffix(".tmp.png")
        fig.savefig(tmp)
        plt.close(fig)

        frames.append(imageio.imread(tmp))
        tmp.unlink(missing_ok=True)

    imageio.mimsave(output_path, frames, duration=0.16)


def save_visibility_curve_png(sweep: SweepResult, output_path: Path) -> None:
    df = sweep.visibility_vs_tphi

    fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=160)
    ax.plot(df["T_phi"] * 1e6, df["visibility"], "o-", label="simulated")
    ax.plot(df["T_phi"] * 1e6, df["visibility_fit"], "--", label="fit")
    ax.set_xscale("log")
    ax.set_xlabel("T_phi (µs)")
    ax.set_ylabel("Fringe visibility")
    ax.set_title("Visibility vs decoherence time")
    ax.grid(alpha=0.35, linestyle="--")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def save_limits_compare_png(sweep: SweepResult, output_path: Path) -> None:
    df = sweep.limits_df

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=160)
    ax.bar(df["case"], df["visibility"], color=["#4f46e5", "#ef4444"])
    ax.set_ylim(0, max(0.05, float(df["visibility"].max()) * 1.2))
    ax.set_ylabel("Visibility")
    ax.set_title("No-decoherence vs Full-decoherence")
    ax.grid(axis="y", alpha=0.35, linestyle="--")
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
