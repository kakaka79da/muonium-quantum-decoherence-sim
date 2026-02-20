# Theory

## Muon / Muonium

- Muon: heavy lepton.
- Muonium: bound state `Mu = μ+ + e−`.

## Superposition

Path basis uses `|L⟩` and `|R⟩`.
Initial superposed state:

`|ψ⟩ = (|L⟩ + e^{iφ}|R⟩)/√2`

## Density Matrix

The model uses a 2x2 density matrix for path coherence tracking:

`ρ = [[1/2, (γ/2)e^{iφ}], [(γ/2)e^{-iφ}, 1/2]]`

(Off-diagonal is normalized with 1/2 to ensure positivity.)

## Decoherence / Environmental Phase Noise

- `γ(t) = exp(-t/T_phi) * exp(-σ_phi^2)`
- `T_phi`: decoherence time scale
- `σ_phi`: phase noise level

As `T_phi` decreases or `σ_phi` increases, fringes fade.

## Classical Monte Carlo vs Quantum Phase Modeling

- Classical C++ beam module: propagation, TOF, decay sampling.
- Quantum module: coherence and interference at detector projection.

한국어 요약:
- 고전 모듈은 입자 궤적/시간/붕괴를 다루고,
- 양자 모듈은 위상, 밀도행렬, 디코히런스를 다룹니다.
