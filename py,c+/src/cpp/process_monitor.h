#pragma once

#include <windows.h>
#include <string>
#include <functional>
#include <vector>

// Struct compatível com o binding e implementação
struct ProcessMetrics {
    float cpu_usage = 0.0f;
    float ram_usage_mb = 0.0f;
    float peak_ram_mb = 0.0f;
    bool is_running = false;
};

class ProcessMonitor {
public:
    ProcessMonitor();
    ~ProcessMonitor();

    // Métodos implementados em process_monitor.cpp
    bool launch_process(const std::string& exe_path);
    bool is_process_running() const;
    ProcessMetrics get_metrics();
    void terminate();
    void wait_for_exit();

    // Callbacks
    void set_on_process_started(std::function<void()> callback);
    void set_on_process_ended(std::function<void()> callback);

private:
    void update_metrics();
    float calculate_cpu_usage();
    float get_ram_usage_mb();

    bool process_running;
    HANDLE process_handle;
    PROCESS_INFORMATION process_info;
    DWORD num_processors; // Usando DWORD para coincidir com GetSystemInfo

    ProcessMetrics current_metrics;

    // Variáveis para cálculo de CPU
    ULARGE_INTEGER last_cpu;
    ULARGE_INTEGER last_sys_cpu;
    ULARGE_INTEGER last_user_cpu;

    std::function<void()> on_started;
    std::function<void()> on_ended;
};
