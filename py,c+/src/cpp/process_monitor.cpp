#include "process_monitor.h"
#include <iostream>
#include <thread>
#include <chrono>
#include <psapi.h>

ProcessMonitor::ProcessMonitor() 
    : process_running(false), process_handle(NULL) {
    
#ifdef _WIN32
    SYSTEM_INFO sysInfo;
    GetSystemInfo(&sysInfo);
    num_processors = sysInfo.dwNumberOfProcessors;
    
    ZeroMemory(&process_info, sizeof(PROCESS_INFORMATION));
    
    last_cpu.QuadPart = 0;
    last_sys_cpu.QuadPart = 0;
    last_user_cpu.QuadPart = 0;
#endif
    
    current_metrics = {0.0f, 0.0f, 0.0f, false};
}

ProcessMonitor::~ProcessMonitor() {
    if (process_running) {
        terminate();
    }
}

bool ProcessMonitor::launch_process(const std::string& exe_path) {
#ifdef _WIN32
    STARTUPINFOA startup_info;
    ZeroMemory(&startup_info, sizeof(startup_info));
    startup_info.cb = sizeof(startup_info);
    
    // Criar processo
    BOOL result = CreateProcessA(
        exe_path.c_str(),
        NULL,
        NULL,
        NULL,
        FALSE,
        0,
        NULL,
        NULL,
        &startup_info,
        &process_info
    );
    
    if (result) {
        process_handle = process_info.hProcess;
        process_running = true;
        current_metrics.is_running = true;
        
        if (on_started) {
            on_started();
        }
        
        return true;
    }
    
    return false;
#else
    return false;
#endif
}

bool ProcessMonitor::is_process_running() const {
#ifdef _WIN32
    if (!process_running || !process_handle) {
        return false;
    }
    
    DWORD exit_code;
    if (GetExitCodeProcess(process_handle, &exit_code)) {
        return (exit_code == STILL_ACTIVE);
    }
    
    return false;
#else
    return false;
#endif
}

ProcessMetrics ProcessMonitor::get_metrics() {
    if (is_process_running()) {
        update_metrics();
    } else {
        current_metrics.is_running = false;
    }
    
    return current_metrics;
}

void ProcessMonitor::update_metrics() {
#ifdef _WIN32
    current_metrics.cpu_usage = calculate_cpu_usage();
    current_metrics.ram_usage_mb = get_ram_usage_mb();
    
    if (current_metrics.ram_usage_mb > current_metrics.peak_ram_mb) {
        current_metrics.peak_ram_mb = current_metrics.ram_usage_mb;
    }
#endif
}

float ProcessMonitor::calculate_cpu_usage() {
#ifdef _WIN32
    FILETIME ftime, fsys, fuser;
    ULARGE_INTEGER now, sys, user;
    
    GetSystemTimeAsFileTime(&ftime);
    memcpy(&now, &ftime, sizeof(FILETIME));
    
    GetProcessTimes(process_handle, &ftime, &ftime, &fsys, &fuser);
    memcpy(&sys, &fsys, sizeof(FILETIME));
    memcpy(&user, &fuser, sizeof(FILETIME));
    
    float percent = 0.0f;
    
    if (last_cpu.QuadPart != 0) {
        percent = (sys.QuadPart - last_sys_cpu.QuadPart) +
                  (user.QuadPart - last_user_cpu.QuadPart);
        percent /= (now.QuadPart - last_cpu.QuadPart);
        percent /= num_processors;
        percent *= 100;
    }
    
    last_cpu = now;
    last_user_cpu = user;
    last_sys_cpu = sys;
    
    return percent;
#else
    return 0.0f;
#endif
}

float ProcessMonitor::get_ram_usage_mb() {
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS_EX pmc;
    if (GetProcessMemoryInfo(process_handle, (PROCESS_MEMORY_COUNTERS*)&pmc, sizeof(pmc))) {
        return pmc.WorkingSetSize / (1024.0f * 1024.0f);
    }
    return 0.0f;
#else
    return 0.0f;
#endif
}

void ProcessMonitor::wait_for_exit() {
#ifdef _WIN32
    if (process_handle) {
        WaitForSingleObject(process_handle, INFINITE);
        process_running = false;
        current_metrics.is_running = false;
        
        if (on_ended) {
            on_ended();
        }
        
        CloseHandle(process_info.hProcess);
        CloseHandle(process_info.hThread);
    }
#endif
}

void ProcessMonitor::terminate() {
#ifdef _WIN32
    if (process_running && process_handle) {
        TerminateProcess(process_handle, 0);
        process_running = false;
        current_metrics.is_running = false;
        
        CloseHandle(process_info.hProcess);
        CloseHandle(process_info.hThread);
    }
#endif
}

void ProcessMonitor::set_on_process_started(std::function<void()> callback) {
    on_started = callback;
}

void ProcessMonitor::set_on_process_ended(std::function<void()> callback) {
    on_ended = callback;
}