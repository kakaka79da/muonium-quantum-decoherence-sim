from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from .config import AppConfig, load_config
from .simulation import (
    ensure_beam_csv,
    run_all_surfaces,
    simulate_profile,
    write_summary_json,
)
from .visualization import (
    save_decoherence_surface_html,
    save_fringe_decay_gif,
    save_geometry_3d_html,
    save_interference_surface_html,
    save_limits_compare_png,
    save_visibility_curve_png,
)


def _output_paths(base: Path) -> dict[str, Path]:
    return {
        "interference": base / "interference_surface.html",
        "decoherence": base / "decoherence_surface.html",
        "geometry": base / "geometry_3d.html",
        "gif": base / "fringe_decay.gif",
        "summary": base / "summary.json",
        "vis_png": base / "visibility_vs_tphi.png",
        "limits_png": base / "decoherence_limits.png",
        "sweep_csv": base / "parameter_sweep.csv",
        "vis_csv": base / "visibility_vs_tphi.csv",
        "limits_csv": base / "decoherence_limits.csv",
    }


def run_command(cfg: AppConfig, repo_root: Path) -> None:
    beam_csv = ensure_beam_csv(cfg, repo_root)
    beam_df = pd.read_csv(beam_csv)

    out_dir = repo_root / cfg.paths.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    p = _output_paths(out_dir)

    core = simulate_profile(beam_df, cfg.simulation)
    sweep = run_all_surfaces(beam_df, cfg)

    save_geometry_3d_html(cfg, core, p["geometry"])
    save_interference_surface_html(cfg, core, sweep, p["interference"])
    save_decoherence_surface_html(cfg, core, sweep, p["decoherence"])
    save_fringe_decay_gif(cfg, beam_df, p["gif"])
    save_visibility_curve_png(sweep, p["vis_png"])
    save_limits_compare_png(sweep, p["limits_png"])

    sweep.visibility_vs_tphi.to_csv(p["vis_csv"], index=False)
    sweep.limits_df.to_csv(p["limits_csv"], index=False)
    write_summary_json(p["summary"], cfg, core, sweep)

    print(f"[ok] beam_csv: {beam_csv}")
    for key in [
        "geometry",
        "interference",
        "decoherence",
        "gif",
        "vis_png",
        "limits_png",
        "summary",
        "vis_csv",
        "limits_csv",
    ]:
        print(f"[ok] {key}: {p[key]}")


def sweep_command(cfg: AppConfig, repo_root: Path) -> None:
    beam_csv = ensure_beam_csv(cfg, repo_root)
    beam_df = pd.read_csv(beam_csv)

    out_dir = repo_root / cfg.paths.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "parameter_sweep.csv"

    rows = []
    seed0 = cfg.simulation.seed

    for d in cfg.sweeps.d_values:
        for L in cfg.sweeps.L_values:
            for tphi in cfg.sweeps.T_phi_values:
                for sig in cfg.sweeps.sigma_phi_values:
                    for n in cfg.sweeps.N_values:
                        sim = replace(
                            cfg.simulation,
                            d=float(d),
                            L=float(L),
                            T_phi=float(tphi),
                            sigma_phi=float(sig),
                            N=int(n),
                            seed=seed0,
                        )
                        seed0 += 1
                        core = simulate_profile(beam_df, sim)
                        vis = (np.max(core.intensity) - np.min(core.intensity)) / (
                            np.max(core.intensity) + np.min(core.intensity)
                        )
                        rows.append(
                            {
                                "d": d,
                                "L": L,
                                "T_phi": tphi,
                                "sigma_phi": sig,
                                "N": n,
                                "visibility": float(vis),
                            }
                        )

    pd.DataFrame(rows).to_csv(out_csv, index=False)
    print(f"[ok] sweep_csv: {out_csv}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quantum_module",
        description="Muonium density-matrix simulation",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Run full hybrid simulation and generate outputs")
    p_run.add_argument("--config", default="configs/default.yaml")

    p_sw = sub.add_parser("sweep", help="Run full parameter grid sweep")
    p_sw.add_argument("--config", default="configs/default.yaml")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[1]
    cfg = load_config(args.config)

    if args.cmd == "run":
        run_command(cfg, repo_root)
    else:
        sweep_command(cfg, repo_root)
