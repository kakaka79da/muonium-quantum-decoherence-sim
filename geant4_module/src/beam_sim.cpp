#include "beam_sim.hpp"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <random>
#include <stdexcept>

#ifdef USE_GEANT4
#include "G4SystemOfUnits.hh"
#endif

namespace muonium {
namespace {

constexpr double kMuoniumMassKg = 1.892e-28;              // mu+ + e-
constexpr double kMeVToJoule = 1.602176634e-13;           // 1 MeV in Joule
constexpr double kMinEnergyMeV = 1.0e-4;                  // numerical guard
constexpr double kMinDirZ = 1.0e-3;                       // avoid huge TOF
constexpr double kMinVelocity = 1.0;                      // avoid divide-by-zero

}  // namespace

std::vector<BeamEvent> generate_beam_events(const BeamConfig& cfg) {
    if (cfg.n_particles == 0) {
        throw std::invalid_argument("n_particles must be > 0");
    }

    std::mt19937_64 rng(cfg.seed);
    std::normal_distribution<double> e_dist(cfg.mean_energy_mev, cfg.sigma_energy_mev);
    std::normal_distribution<double> a_dist(0.0, cfg.divergence_sigma_mrad * 1.0e-3);
    std::uniform_real_distribution<double> u01(0.0, 1.0);

    const double path_length = 2.0 * cfg.grating_separation_m;

    std::vector<BeamEvent> out;
    out.reserve(cfg.n_particles);

    for (std::size_t i = 0; i < cfg.n_particles; ++i) {
        double energy_mev = std::max(kMinEnergyMeV, e_dist(rng));
        const double energy_joule = energy_mev * kMeVToJoule;

        // 비상대론 근사 속도: v = sqrt(2E/m)
        const double velocity = std::max(kMinVelocity, std::sqrt(2.0 * energy_joule / kMuoniumMassKg));

        const double theta_x = a_dist(rng);
        const double theta_y = a_dist(rng);
        const double raw_z = 1.0;

        const double norm = std::sqrt(theta_x * theta_x + theta_y * theta_y + raw_z * raw_z);
        const double dir_x = theta_x / norm;
        const double dir_y = theta_y / norm;
        const double dir_z = std::max(kMinDirZ, raw_z / norm);

        const double tof = path_length / (velocity * dir_z);
        const double survival = std::exp(-tof / cfg.tau_seconds);
        const int decay_flag = (u01(rng) < (1.0 - survival)) ? 1 : 0;

        out.push_back(BeamEvent{
            i,
            energy_mev,
            velocity,
            dir_x,
            dir_y,
            dir_z,
            tof,
            decay_flag,
            survival,
        });
    }

    return out;
}

void write_csv(const std::string& path, const std::vector<BeamEvent>& events) {
    const std::filesystem::path p(path);
    if (p.has_parent_path()) {
        std::filesystem::create_directories(p.parent_path());
    }

    std::ofstream ofs(path);
    if (!ofs) {
        throw std::runtime_error("Failed to open CSV file: " + path);
    }

    ofs << "event_id,energy_mev,velocity_mps,dir_x,dir_y,dir_z,tof_s,decay_flag,survival_prob\n";
    ofs << std::setprecision(12);

    for (const auto& e : events) {
        ofs << e.event_id << ',' << e.energy_mev << ',' << e.velocity_mps << ',' << e.dir_x << ','
            << e.dir_y << ',' << e.dir_z << ',' << e.tof_s << ',' << e.decay_flag << ','
            << e.survival_prob << '\n';
    }
}

}  // namespace muonium
