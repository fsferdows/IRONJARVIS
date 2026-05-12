"""
System Intelligence Skill
==========================
Deep macOS system insight: CPU, RAM, disk, battery, network, 
running processes, installed apps, and more.
Makes JARVIS a true AGI that knows everything about the Mac.
"""

import subprocess
import platform
import os
import json
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class SystemIntelligence:
    """Deep Mac system intelligence — knows everything about the Boss's machine"""

    def __init__(self):
        self.cache = {}
        self.cache_ttl = 30  # seconds
        self.last_cache_time = 0
        logger.info("✓ System Intelligence initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route system intelligence actions"""
        try:
            handlers = {
                'sysinfo_full': self.get_full_report,
                'sysinfo_cpu': self.get_cpu_info,
                'sysinfo_memory': self.get_memory_info,
                'sysinfo_disk': self.get_disk_info,
                'sysinfo_battery': self.get_battery_info,
                'sysinfo_network': self.get_network_info,
                'sysinfo_processes': self.get_top_processes,
                'sysinfo_apps': self.get_installed_apps,
                'sysinfo_uptime': self.get_uptime,
                'sysinfo_wifi': self.get_wifi_info,
                'sysinfo_bluetooth': self.get_bluetooth_info,
                'sysinfo_storage': self.get_storage_details,
                'sysinfo_displays': self.get_display_info,
                'sysinfo_os': self.get_os_info,
            }

            handler = handlers.get(action_type)
            if handler:
                result = handler(params) if action_type != 'sysinfo_full' else handler()
                return {"success": True, "message": result, "data": result}
            
            return {"success": False, "error": f"Unknown sysinfo action: {action_type}"}

        except Exception as e:
            logger.error(f"System Intelligence error: {e}")
            return {"success": False, "error": str(e)}

    def _run(self, cmd: str, timeout: int = 10) -> str:
        """Run a shell command safely"""
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=timeout
            )
            return result.stdout.strip()
        except Exception:
            return ""

    def get_full_report(self) -> str:
        """Get comprehensive system report"""
        parts = []
        
        # OS Info
        os_info = self.get_os_info({})
        parts.append(f"System: {os_info}")
        
        # CPU
        cpu_info = self.get_cpu_info({})
        parts.append(f"CPU: {cpu_info}")
        
        # Memory
        mem_info = self.get_memory_info({})
        parts.append(f"Memory: {mem_info}")
        
        # Disk
        disk_info = self.get_disk_info({})
        parts.append(f"Storage: {disk_info}")
        
        # Battery
        battery = self.get_battery_info({})
        if battery and "not available" not in battery.lower():
            parts.append(f"Battery: {battery}")
        
        # Network
        net = self.get_network_info({})
        parts.append(f"Network: {net}")
        
        # Uptime
        uptime = self.get_uptime({})
        parts.append(f"Uptime: {uptime}")
        
        return "\n".join(parts)

    def get_cpu_info(self, params: Dict) -> str:
        """Get CPU information"""
        chip = self._run("sysctl -n machdep.cpu.brand_string")
        cores = self._run("sysctl -n hw.ncpu")
        
        # CPU usage
        cpu_usage = self._run("ps -A -o %cpu | awk '{s+=$1} END {printf \"%.1f\", s}'")
        
        return f"{chip}, {cores} cores, {cpu_usage}% usage"

    def get_memory_info(self, params: Dict) -> str:
        """Get RAM usage"""
        total = self._run("sysctl -n hw.memsize")
        if total:
            total_gb = int(total) / (1024**3)
        else:
            total_gb = 0
        
        # Get memory pressure
        vm_stat = self._run("vm_stat")
        pages_free = 0
        pages_active = 0
        pages_inactive = 0
        pages_wired = 0
        
        for line in vm_stat.split('\n'):
            if 'Pages free' in line:
                pages_free = int(line.split(':')[1].strip().rstrip('.'))
            elif 'Pages active' in line:
                pages_active = int(line.split(':')[1].strip().rstrip('.'))
            elif 'Pages inactive' in line:
                pages_inactive = int(line.split(':')[1].strip().rstrip('.'))
            elif 'Pages wired' in line:
                pages_wired = int(line.split(':')[1].strip().rstrip('.'))
        
        page_size = 16384  # macOS default
        used_gb = (pages_active + pages_wired) * page_size / (1024**3)
        free_gb = total_gb - used_gb
        usage_pct = (used_gb / total_gb * 100) if total_gb > 0 else 0
        
        return f"{total_gb:.0f}GB total, {used_gb:.1f}GB used ({usage_pct:.0f}%), {free_gb:.1f}GB free"

    def get_disk_info(self, params: Dict) -> str:
        """Get disk usage"""
        total, used, free = shutil.disk_usage("/")
        total_gb = total / (1024**3)
        used_gb = used / (1024**3)
        free_gb = free / (1024**3)
        usage_pct = (used / total * 100)
        
        return f"{total_gb:.0f}GB total, {used_gb:.0f}GB used ({usage_pct:.0f}%), {free_gb:.0f}GB free"

    def get_battery_info(self, params: Dict) -> str:
        """Get battery status"""
        battery = self._run("pmset -g batt")
        if not battery:
            return "Battery information not available"
        
        # Parse battery percentage
        import re
        pct_match = re.search(r'(\d+)%', battery)
        charging = 'charging' in battery.lower() or 'ac power' in battery.lower()
        
        if pct_match:
            pct = pct_match.group(1)
            status = "Charging" if charging else "On Battery"
            
            # Time remaining
            time_match = re.search(r'(\d+:\d+) remaining', battery)
            time_str = f", {time_match.group(1)} remaining" if time_match else ""
            
            return f"{pct}% ({status}){time_str}"
        
        return "Battery information not available"

    def get_network_info(self, params: Dict) -> str:
        """Get network information"""
        # Get IP
        ip = self._run("ipconfig getifaddr en0")
        if not ip:
            ip = self._run("ipconfig getifaddr en1")
        
        # Public IP
        public_ip = self._run("curl -s --max-time 3 ifconfig.me")
        
        parts = []
        if ip:
            parts.append(f"Local IP: {ip}")
        if public_ip:
            parts.append(f"Public IP: {public_ip}")
        
        return ", ".join(parts) if parts else "No network connection detected"

    def get_wifi_info(self, params: Dict) -> str:
        """Get WiFi details"""
        wifi = self._run("/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport -I 2>/dev/null")
        
        if not wifi:
            return "WiFi information not available"
        
        ssid = ""
        signal = ""
        for line in wifi.split('\n'):
            line = line.strip()
            if line.startswith('SSID:'):
                ssid = line.split(':')[1].strip()
            elif line.startswith('agrCtlRSSI:'):
                signal = line.split(':')[1].strip() + " dBm"
        
        if ssid:
            return f"Connected to '{ssid}', Signal: {signal}"
        return "Not connected to WiFi"

    def get_bluetooth_info(self, params: Dict) -> str:
        """Get Bluetooth status"""
        bt = self._run("system_profiler SPBluetoothDataType 2>/dev/null | head -20")
        if 'Bluetooth' in bt:
            state = "On" if 'State: On' in bt or 'Bluetooth Power: On' in bt else "Off"
            return f"Bluetooth: {state}"
        return "Bluetooth information not available"

    def get_top_processes(self, params: Dict) -> str:
        """Get top CPU/memory consuming processes"""
        top_type = params.get("sort", "cpu")
        count = params.get("count", 5)
        
        if top_type == "memory":
            output = self._run(f"ps aux --sort=-%mem | head -n {count + 1}")
        else:
            output = self._run(f"ps aux --sort=-%cpu | head -n {count + 1}")
        
        if not output:
            return "Could not retrieve process information"
        
        lines = output.strip().split('\n')
        if len(lines) <= 1:
            return "No processes found"
        
        results = []
        for line in lines[1:count+1]:
            parts = line.split(None, 10)
            if len(parts) >= 11:
                cpu = parts[2]
                mem = parts[3]
                cmd = parts[10].split('/')[-1][:30]
                results.append(f"{cmd}: CPU {cpu}%, MEM {mem}%")
        
        return f"Top {count} by {top_type}:\n" + "\n".join(results)

    def get_installed_apps(self, params: Dict) -> str:
        """List installed applications"""
        apps = self._run("ls /Applications/ | grep '.app' | sed 's/.app$//' | head -20")
        if apps:
            app_list = apps.split('\n')
            return f"Installed Apps ({len(app_list)} shown): " + ", ".join(app_list)
        return "Could not list applications"

    def get_uptime(self, params: Dict) -> str:
        """Get system uptime"""
        uptime = self._run("uptime")
        if uptime:
            # Clean up the uptime string
            import re
            match = re.search(r'up\s+(.+?),\s+\d+\s+user', uptime)
            if match:
                return match.group(1).strip()
        return uptime or "Uptime not available"

    def get_storage_details(self, params: Dict) -> str:
        """Get detailed storage breakdown"""
        # Get disk usage by major directories
        home = os.path.expanduser("~")
        dirs_to_check = {
            "Desktop": os.path.join(home, "Desktop"),
            "Documents": os.path.join(home, "Documents"),
            "Downloads": os.path.join(home, "Downloads"),
            "Pictures": os.path.join(home, "Pictures"),
            "Music": os.path.join(home, "Music"),
            "Movies": os.path.join(home, "Movies"),
        }
        
        results = []
        for name, path in dirs_to_check.items():
            if os.path.exists(path):
                size = self._run(f"du -sh '{path}' 2>/dev/null | cut -f1")
                if size:
                    results.append(f"{name}: {size}")
        
        return "Storage by folder:\n" + "\n".join(results) if results else "Could not analyze storage"

    def get_display_info(self, params: Dict) -> str:
        """Get display information"""
        display = self._run("system_profiler SPDisplaysDataType 2>/dev/null | grep -E 'Resolution|Display Type|Chipset' | head -6")
        if display:
            return display.strip()
        return "Display information not available"

    def get_os_info(self, params: Dict) -> str:
        """Get OS information"""
        os_name = platform.system()
        os_version = platform.mac_ver()[0]
        arch = platform.machine()
        hostname = platform.node()
        
        return f"macOS {os_version} ({arch}), Hostname: {hostname}"
