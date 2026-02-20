cmake_minimum_required(VERSION 3.16)
project(muonium_geant4_beam LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(USE_GEANT4 "Build with Geant4 linkage" OFF)

add_library(beam_core STATIC
    src/beam_sim.cpp
)

target_include_directories(beam_core PUBLIC include)

target_compile_options(beam_core PRIVATE -Wall -Wextra -Wpedantic)

add_executable(muonium_beam_sim src/main.cpp)
target_link_libraries(muonium_beam_sim PRIVATE beam_core)

if(USE_GEANT4)
    find_package(Geant4 REQUIRED)
    target_compile_definitions(beam_core PUBLIC USE_GEANT4=1)
    target_link_libraries(beam_core PUBLIC ${Geant4_LIBRARIES})
    target_include_directories(beam_core PUBLIC ${Geant4_INCLUDE_DIRS})
endif()
