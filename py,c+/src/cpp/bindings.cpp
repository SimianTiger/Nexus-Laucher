#include <pybind11/pybind11.h>
#include <pybind11/functional.h>
#include "game_launcher.h"
#include "process_monitor.h" // <--- ADICIONE ISSO AQUI

namespace py = pybind11;

PYBIND11_MODULE(game_launcher_native, m) {
    m.doc() = "Módulo nativo C++ para lançamento e monitoramento de jogos";
    
    // O pybind precisa conhecer a struct antes da classe que a usa
    py::class_<ProcessMetrics>(m, "ProcessMetrics")
        .def(py::init<>())
        .def_readwrite("cpu_usage", &ProcessMetrics::cpu_usage)
        .def_readwrite("ram_usage_mb", &ProcessMetrics::ram_usage_mb)
        .def_readwrite("peak_ram_mb", &ProcessMetrics::peak_ram_mb)
        .def_readwrite("is_running", &ProcessMetrics::is_running);
    
    py::class_<GameLauncher>(m, "GameLauncher")
        .def(py::init<>())
        .def("launch_game", &GameLauncher::launch_game)
        .def("is_game_running", &GameLauncher::is_game_running)
        .def("get_game_metrics", &GameLauncher::get_game_metrics)
        .def("stop_game", &GameLauncher::stop_game)
        .def("set_on_game_started", &GameLauncher::set_on_game_started)
        .def("set_on_game_closed", &GameLauncher::set_on_game_closed);
}