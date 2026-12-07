# A stand-in for the game, built against the *installed* SDK the way the game is.
#
# It has what matters to the recompiled-module loader and nothing else: a host executable
# linked to the SDK's runtime through the SDK's CMake package, and a shared library named
# <project>_<module> that the SDK's own rexglue_configure_module_target places beside the host
# -- the same call the generated CMake of a real project makes. No game, no generated code.
#
# nix/sdk-consumer-check.nix builds it and runs it; see host.cpp for what is checked.
cmake_minimum_required(VERSION 3.25)
project(sdkcheck LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(rexglue REQUIRED)

add_executable(sdkcheck_host host.cpp)
target_link_libraries(sdkcheck_host PRIVATE rex::runtime ${CMAKE_DL_LIBS})

# "sdkcheck_demo" is <project>_<module>, which is how the code generator names the library of
# a recompiled module and what it writes into the module registry as shared_lib_name.
add_library(sdkcheck_demo SHARED module.cpp)
rexglue_configure_module_target(sdkcheck_demo HOST sdkcheck_host)
