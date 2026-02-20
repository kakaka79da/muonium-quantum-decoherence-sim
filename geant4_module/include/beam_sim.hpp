#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace muonium {

struct BeamConfig {
    std::size_t n_particles = 50000;
    double mean_energy_mev = 0.15;
    double sigma_energy_mev = 0.03;
    double divergence_sigma_mrad = 1.0;
    double grating_separation_m = 0.005;  // G1-G2 = G2-G3 = L
    double tau_seconds = 2.2e-6;
    std::uint64_t seed = 42;
};

struct BeamEvent {
    std::size_t event_id = 0;
    double energy_mev = 0.0;
    double velocity_mps = 0.0;
    double dir_x = 0.0;
    double dir_y = 0.0;
    double dir_z = 1.0;
    double tof_s = 0.0;
    int decay_flag = 0;
    double survival_prob = 0.0;
};

std::vector<BeamEvent> generate_beam_events(const BeamConfig& cfg);
void write_csv(const std::string& path, const std::vector<BeamEvent>& events);

}  // namespace muonium
