# geant4_module

This C++ module generates realistic muonium beam event samples and exports:

- `geant4_output/beam_data.csv`

Build locally:

```bash
cmake -S geant4_module -B geant4_module/build
cmake --build geant4_module/build --config Release
./geant4_module/build/muonium_beam_sim --output geant4_output/beam_data.csv --N 50000
```

`USE_GEANT4` option is provided for environments with Geant4 installed:

```bash
cmake -S geant4_module -B geant4_module/build -DUSE_GEANT4=ON
```
