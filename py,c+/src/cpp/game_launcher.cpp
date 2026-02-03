#include "game_launcher.h"
#include <iostream>

GameLauncher::GameLauncher() {
    monitor = std::make_unique<ProcessMonitor>();
}

GameLauncher::~GameLauncher() {
    if (is_game_running()) {
        stop_game();
    }
}

bool GameLauncher::launch_game(const std::string& exe_path) {
    // Configurar callbacks do monitor
    monitor->set_on_process_started([this]() {
        if (game_started_callback) {
            game_started_callback();
        }
    });
    
    monitor->set_on_process_ended([this]() {
        final_metrics = monitor->get_metrics();
        
        if (game_closed_callback) {
            game_closed_callback(final_metrics);
        }
    });
    
    return monitor->launch_process(exe_path);
}

bool GameLauncher::is_game_running() const {
    return monitor->is_process_running();
}

ProcessMetrics GameLauncher::get_game_metrics() {
    return monitor->get_metrics();
}

void GameLauncher::stop_game() {
    monitor->terminate();
}

void GameLauncher::set_on_game_started(std::function<void()> callback) {
    game_started_callback = callback;
}

void GameLauncher::set_on_game_closed(std::function<void(ProcessMetrics)> callback) {
    game_closed_callback = callback;
}