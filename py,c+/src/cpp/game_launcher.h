#ifndef GAME_LAUNCHER_H
#define GAME_LAUNCHER_H

#include "process_monitor.h"
#include <string>
#include <memory>
#include <functional>

class GameLauncher {
public:
    GameLauncher();
    ~GameLauncher();
    
    bool launch_game(const std::string& exe_path);
    bool is_game_running() const;
    ProcessMetrics get_game_metrics();
    void stop_game();
    
    // Callbacks Python
    void set_on_game_started(std::function<void()> callback);
    void set_on_game_closed(std::function<void(ProcessMetrics)> callback);
    
private:
    std::unique_ptr<ProcessMonitor> monitor;
    std::function<void()> game_started_callback;
    std::function<void(ProcessMetrics)> game_closed_callback;
    
    ProcessMetrics final_metrics;
};

#endif // GAME_LAUNCHER_H