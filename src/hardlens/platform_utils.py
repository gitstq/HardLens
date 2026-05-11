"""
Platform detection and cross-platform utility module.
Provides unified interfaces for hardware information gathering across
Linux, macOS, and Windows operating systems.
"""

import os
import sys
import platform
import subprocess
from enum import Enum
from typing import Optional


class OSType(Enum):
    """Supported operating system types."""
    LINUX = "linux"
    MACOS = "macos"
    WINDOWS = "windows"
    UNKNOWN = "unknown"


def detect_os() -> OSType:
    """Detect the current operating system."""
    system = platform.system().lower()
    if system == "linux":
        return OSType.LINUX
    elif system == "darwin":
        return OSType.MACOS
    elif system == "windows":
        return OSType.WINDOWS
    return OSType.UNKNOWN


def run_command(cmd: str, timeout: int = 10) -> tuple[bool, str]:
    """
    Execute a shell command safely and return (success, output).
    
    Args:
        cmd: Shell command to execute
        timeout: Maximum execution time in seconds
        
    Returns:
        Tuple of (success: bool, output: str)
    """
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except (subprocess.TimeoutExpired, OSError) as e:
        return False, str(e)


def read_sysfs(path: str) -> Optional[str]:
    """
    Read a sysfs file on Linux.
    
    Args:
        path: Absolute path to the sysfs file
        
    Returns:
        File content as string, or None if not readable
    """
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                return f.read().strip()
    except (IOError, OSError):
        pass
    return None


def format_bytes(size_bytes: int) -> str:
    """
    Format byte count to human-readable string.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Human-readable size string (e.g., "256 GB")
    """
    if size_bytes <= 0:
        return "0 B"
    
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    index = 0
    size = float(size_bytes)
    
    while size >= 1024.0 and index < len(units) - 1:
        size /= 1024.0
        index += 1
    
    if index == 0:
        return f"{int(size)} {units[index]}"
    return f"{size:.1f} {units[index]}"


def format_speed(speed_bps: float) -> str:
    """
    Format bits per second to human-readable speed string.
    
    Args:
        speed_bps: Speed in bits per second
        
    Returns:
        Human-readable speed string (e.g., "5.0 Gbps")
    """
    if speed_bps <= 0:
        return "Unknown"
    
    units = ["bps", "Kbps", "Mbps", "Gbps", "Tbps"]
    index = 0
    speed = float(speed_bps)
    
    while speed >= 1000.0 and index < len(units) - 1:
        speed /= 1000.0
        index += 1
    
    return f"{speed:.1f} {units[index]}"


def get_current_os_info() -> dict:
    """
    Get detailed current OS information.
    
    Returns:
        Dictionary with OS details
    """
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "hostname": platform.node(),
        "python_version": platform.python_version(),
        "os_type": detect_os().value
    }
