# Muonium Quantum Decoherence Hybrid Simulation

Hybrid framework combining:

1. **Geant4/C++ propagation module** (beam, TOF, decay export)
2. **Python density-matrix module** (superposition + decoherence)
3. **3D interactive visualization**

한국어 요약:
- 이 프로젝트는 Geant4 기반 전파 모듈과 밀도행렬 기반 양자 모듈을 결합한 하이브리드 시뮬레이션입니다.
- 중력 위상 이동, 붕괴, 환경 디코히런스가 간섭무늬에 미치는 영향을 연구 데모 형태로 보여줍니다.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m quantum_module run --config configs/default.yaml
```

Main outputs:

- `geant4_output/beam_data.csv`
- `outputs/interference_surface.html`
- `outputs/decoherence_surface.html`
- `outputs/geometry_3d.html`
- `outputs/fringe_decay.gif`

## Authors / 제작자

- Byeongjin Kwon (@kakaka79da)
- Minho Kang (@kakaka79da)

Affiliation: Independent Research Project
