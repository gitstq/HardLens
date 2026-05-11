"""
HardLens - Lightweight Cross-Platform Hardware Device Intelligent Diagnostic Engine
轻量级跨平台硬件设备智能诊断引擎

Usage:
    python -m hardlens              # Run full diagnostic
    python -m hardlens -v           # Verbose mode
    python -m hardlens --export json  # Export as JSON
    python -m hardlens --help       # Show help
"""

from .cli import main

if __name__ == "__main__":
    main()
