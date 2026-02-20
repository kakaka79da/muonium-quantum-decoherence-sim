# muonium-quantum-decoherence-sim

Hybrid Geant4 + density-matrix simulation of muonium quantum superposition, interference, and decoherence.

## Scope

This project couples:

1. `geant4_module/` (C++)
2. `quantum_module/` (Python density matrix)
3. 3D interactive outputs (Plotly + GIF)

## Quickstart (End-to-End)

```bash
git clone https://github.com/kakaka79da/muonium-quantum-decoherence-sim.git
cd muonium-quantum-decoherence-sim
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m quantum_module run --config configs/default.yaml
```

Outputs generated:

- `geant4_output/beam_data.csv`
- `outputs/interference_surface.html`
- `outputs/decoherence_surface.html`
- `outputs/geometry_3d.html`
- `outputs/fringe_decay.gif`

Optional full parameter grid sweep:

```bash
python -m quantum_module sweep --config configs/default.yaml
```

## Physics Model (Summary)

- TOF: `t = 2L / (v * dir_z)`
- Decay weight: sampled plus survival probability from C++ module
- Gravity phase: `phi = 2π(0.5*g*t^2 / d)`
- Coherence factor: `gamma(t)=exp(-t/T_phi)*exp(-sigma_phi^2)`
- Density matrix path basis `{|L>, |R>}`
- Detector intensity: `I(x)=Tr(ρ Π_x)`

## Documentation

- `docs/index.md`
- `docs/theory.md`
- `docs/hybrid_model.md`
- `docs/results.md`

## Reproducibility

- Fixed seeds in both C++ and Python configs
- Unit tests cover trace/positivity/phase/decoherence limits
- CI runs C++ build + Python lint/tests

## 👨‍🔬 Authors

**Byeongjin Kwon** (@kakaka79da)  
Muonium quantum superposition/decoherence modeling, hybrid simulation framework

**Minho Kang** (@kakaka79da)  
Quantum system architecture, interferometer scenario design, research direction

Affiliation: Independent Research Project

This project is intended for research use and academic development.

## License

Apache-2.0 (`LICENSE`).
