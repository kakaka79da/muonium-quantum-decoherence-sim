#include "beam_sim.hpp"

#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {

void print_help() {
    std::cout << "muonium_beam_sim options:\n"
              << "  --output <path>            CSV output path\n"
              << "  --N <int>                  number of particles\n"
              << "  --mean-energy-mev <float>  mean kinetic energy [MeV]\n"
              << "  --sigma-energy-mev <float> sigma of kinetic energy [MeV]\n"
              << "  --divergence-mrad <float>  angular sigma [mrad]\n"
              << "  --L <float>                grating spacing L [m]\n"
              << "  --tau-us <float>           lifetime [microsecond]\n"
              << "  --seed <int>               RNG seed\n"
              << "  --help                     show this help\n";
}

}  // namespace

int main(int argc, char** argv) {
    std::string output = "geant4_output/beam_data.csv";
    muonium::BeamConfig cfg;

    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];

        auto need_value = [&](const std::string& key) -> std::string {
            if (i + 1 >= argc) {
                throw std::runtime_error("Missing value for " + key);
            }
            return argv[++i];
        };

        if (arg == "--output") {
            output = need_value(arg);
        } else if (arg == "--N") {
            cfg.n_particles = static_cast<std::size_t>(std::stoull(need_value(arg)));
        } else if (arg == "--mean-energy-mev") {
            cfg.mean_energy_mev = std::stod(need_value(arg));
        } else if (arg == "--sigma-energy-mev") {
            cfg.sigma_energy_mev = std::stod(need_value(arg));
        } else if (arg == "--divergence-mrad") {
            cfg.divergence_sigma_mrad = std::stod(need_value(arg));
        } else if (arg == "--L") {
            cfg.grating_separation_m = std::stod(need_value(arg));
        } else if (arg == "--tau-us") {
            cfg.tau_seconds = std::stod(need_value(arg)) * 1.0e-6;
        } else if (arg == "--seed") {
            cfg.seed = static_cast<std::uint64_t>(std::stoull(need_value(arg)));
        } else if (arg == "--help") {
            print_help();
            return 0;
        } else {
            throw std::runtime_error("Unknown argument: " + arg);
        }
    }

    try {
        const auto events = muonium::generate_beam_events(cfg);
        muonium::write_csv(output, events);

        std::cout << "[ok] Generated " << events.size() << " beam events\n";
        std::cout << "[ok] CSV: " << output << "\n";
    } catch (const std::exception& e) {
        std::cerr << "[error] " << e.what() << "\n";
        return 1;
    }

    return 0;
}
