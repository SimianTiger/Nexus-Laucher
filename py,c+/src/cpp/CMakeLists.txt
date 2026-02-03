cmake_minimum_required(VERSION 3.10)
project(game_launcher_native)

set(CMAKE_CXX_STANDARD 17)

# 1. Encontrar o Python primeiro
find_package(Python3 COMPONENTS Interpreter Development REQUIRED)

# 2. Perguntar ao Python onde o pybind11 está instalado
execute_process(
    COMMAND "${Python3_EXECUTABLE}" -c "import pybind11; print(pybind11.get_cmake_dir())"
    OUTPUT_VARIABLE pybind11_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE
)

message(STATUS "Found pybind11 at: ${pybind11_DIR}")

# 3. Agora podemos encontrar o pacote pybind11 com segurança
find_package(pybind11 CONFIG REQUIRED)

# --- Definição do Módulo ---
pybind11_add_module(game_launcher_native 
    bindings.cpp 
    game_launcher.cpp 
    process_monitor.cpp
)

# Se estiver no Windows, linka as bibliotecas necessárias para processos
if(WIN32)
    target_link_libraries(game_launcher_native PRIVATE pybind11::module psapi)
endif()
