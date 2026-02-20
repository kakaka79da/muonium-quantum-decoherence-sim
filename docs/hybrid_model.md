# Hybrid Model Architecture

## Separation of responsibilities

### Geant4/C++ module (`geant4_module/`)

- Generate muonium beam events with energy/angle spread
- Compute TOF and stochastic decay flag
- Export CSV to `geant4_output/beam_data.csv`

### Quantum/Python module (`quantum_module/`)

- Ingest beam CSV
- Build density matrix per particle
- Apply gravity phase + decoherence model
- Compute `I(x) = Tr(ρ Π_x)`
- Generate surfaces/animation

## Why hybrid?

- Realistic kinematic sampling in compiled C++ pipeline
- Fast research iteration in Python for quantum decoherence studies

한국어 요약:
- 전파는 C++, 양자 해석은 Python으로 분리해 정확도와 개발 속도를 함께 확보합니다.
