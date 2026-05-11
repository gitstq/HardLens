"""
Terminal UI renderer - Beautiful terminal output with colors and formatting.
"""

import sys
import os
from typing import Optional
from .models import DiagnosticReport
from .platform_utils import format_bytes


class TerminalRenderer:
    """Renders diagnostic reports with beautiful terminal formatting."""

    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "bright_red": "\033[91m",
        "bright_green": "\033[92m",
        "bright_yellow": "\033[93m",
        "bright_blue": "\033[94m",
        "bright_magenta": "\033[95m",
        "bright_cyan": "\033[96m",
        "bg_dark": "\033[48;5;236m",
        "bg_blue": "\033[48;5;24m",
    }

    def __init__(self, use_color: bool = True):
        self.use_color = use_color and self._supports_color()
        self._width = self._get_terminal_width()

    def _supports_color(self) -> bool:
        """Check if terminal supports color output."""
        if os.environ.get("NO_COLOR"):
            return False
        if not hasattr(sys.stdout, "isatty"):
            return False
        if not sys.stdout.isatty():
            return False
        return True

    def _get_terminal_width(self) -> int:
        """Get terminal width."""
        try:
            return os.get_terminal_size().columns
        except OSError:
            return 80

    def c(self, color: str, text: str) -> str:
        """Apply color to text."""
        if not self.use_color:
            return text
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"

    def bold(self, text: str) -> str:
        return self.c("bold", text)

    def dim(self, text: str) -> str:
        return self.c("dim", text)

    def separator(self, char: str = "─", color: str = "dim") -> str:
        """Draw a horizontal separator line."""
        return self.c(color, char * self._width)

    def render_report(self, report: DiagnosticReport, verbose: bool = False):
        """
        Render the complete diagnostic report to terminal.
        
        Args:
            report: Complete diagnostic report
            verbose: Whether to show detailed device information
        """
        self._render_header(report)
        self._render_health_overview(report)
        self._render_summary(report)

        if verbose:
            if report.usb_devices:
                self._render_usb_devices(report.usb_devices)
            if report.pci_devices:
                self._render_pci_devices(report.pci_devices)
            if report.storage_devices:
                self._render_storage_devices(report.storage_devices)
            if report.network_devices:
                self._render_network_devices(report.network_devices)
            if report.display_devices:
                self._render_display_devices(report.display_devices)
        else:
            self._render_device_summary(report)

        if report.warnings:
            self._render_warnings(report.warnings)

        if report.recommendations:
            self._render_recommendations(report.recommendations)

        print(self.separator())

    def _render_header(self, report: DiagnosticReport):
        """Render report header."""
        print()
        print(self.c("bright_cyan", "  🔍 HardLens - 硬件设备智能诊断引擎"))
        print(self.c("dim", f"  Hardware Device Intelligent Diagnostic Engine v1.0.0"))
        print()
        print(self.c("dim", f"  📅 {report.timestamp}"))
        print(self.c("dim", f"  🖥️  {report.hostname}"))
        print(self.c("dim", f"  💻 {report.os_info.get('system', '')} "
                     f"{report.os_info.get('release', '')} "
                     f"{report.os_info.get('machine', '')}"))
        print()

    def _render_health_overview(self, report: DiagnosticReport):
        """Render the overall health score."""
        score = report.overall_health_score
        status = report.overall_health_status

        # Health bar
        bar_width = 40
        filled = int(bar_width * score / 100)
        empty = bar_width - filled

        if status == "excellent":
            bar_color = "bright_green"
            emoji = "✨"
        elif status == "good":
            bar_color = "bright_blue"
            emoji = "👍"
        elif status == "warning":
            bar_color = "bright_yellow"
            emoji = "⚠️"
        else:
            bar_color = "bright_red"
            emoji = "🔴"

        bar = self.c(bar_color, "█" * filled) + self.c("dim", "░" * empty)
        print(f"  {emoji} 系统健康度: {self.bold(str(score))}/100")
        print(f"  [{bar}] {self.c(bar_color, status.upper())}")
        print()

    def _render_summary(self, report: DiagnosticReport):
        """Render device count summary."""
        total = (
            len(report.usb_devices) +
            len(report.pci_devices) +
            len(report.storage_devices) +
            len(report.network_devices) +
            len(report.display_devices)
        )

        print(f"  📊 设备总览: {self.bold(str(total))} 个设备")
        print()

        categories = [
            ("🔌", "USB设备", len(report.usb_devices), "bright_cyan"),
            ("🖥️", "PCI设备", len(report.pci_devices), "bright_magenta"),
            ("💾", "存储设备", len(report.storage_devices), "bright_green"),
            ("🌐", "网络设备", len(report.network_devices), "bright_blue"),
            ("📺", "显示设备", len(report.display_devices), "bright_yellow"),
        ]

        for emoji, label, count, color in categories:
            print(f"    {emoji} {label}: {self.c(color, str(count))} 个")

        print()

    def _render_device_summary(self, report: DiagnosticReport):
        """Render compact device summary (non-verbose mode)."""
        print(self.separator())
        print(self.bold("  设备详情"))
        print()

        # USB
        if report.usb_devices:
            print(self.c("bright_cyan", "  🔌 USB设备"))
            for d in report.usb_devices[:10]:
                name = d.product_name or f"{d.vendor_id}:{d.product_id}"
                score_color = self._health_color(d.health_status)
                print(f"    {self.c(score_color, f'●')} {name[:50]} "
                      f"{self.c(score_color, f'{d.health_score}')}")
            if len(report.usb_devices) > 10:
                print(self.dim(f"    ... 还有 {len(report.usb_devices) - 10} 个设备"))
            print()

        # Storage
        if report.storage_devices:
            print(self.c("bright_green", "  💾 存储设备"))
            for d in report.storage_devices:
                name = d.model or d.name
                score_color = self._health_color(d.health_status)
                print(f"    {self.c(score_color, '●')} {name[:40]} "
                      f"{format_bytes(d.size):>10} "
                      f"{d.connection_type:>6} "
                      f"{self.c(score_color, f'{d.health_score}')}")
            print()

        # Network
        if report.network_devices:
            print(self.c("bright_blue", "  🌐 网络设备"))
            for d in report.network_devices:
                status_icon = "🟢" if d.link_status == "up" else "🔴"
                score_color = self._health_color(d.health_status)
                print(f"    {status_icon} {d.interface:<15} "
                      f"{d.ip_address or 'N/A':>15} "
                      f"{d.speed or 'N/A':>10} "
                      f"{self.c(score_color, f'{d.health_score}')}")
            print()

    def _render_usb_devices(self, devices):
        """Render detailed USB device list."""
        print(self.separator())
        print(self.bold("  🔌 USB设备详情"))
        print()
        for i, d in enumerate(devices, 1):
            name = d.product_name or f"{d.vendor_id}:{d.product_id}"
            score_color = self._health_color(d.health_status)
            print(f"  {self.c('bright_cyan', f'[{i}]')} {self.bold(name)}")
            print(f"      厂商: {d.vendor_name or 'Unknown'}  |  "
                  f"ID: {d.vendor_id}:{d.product_id}")
            if d.speed:
                print(f"      速度: {d.speed} Mbps  |  "
                      f"类型: {d.connection_type}")
            if d.max_power:
                print(f"      功耗: {d.max_power}")
            if d.driver:
                print(f"      驱动: {d.driver}")
            if d.capabilities:
                print(f"      功能: {', '.join(d.capabilities)}")
            print(f"      健康度: {self.c(score_color, str(d.health_score))}/100 "
                  f"({d.health_status})")
            for issue in d.issues:
                print(f"      {self.c('yellow', f'⚠ {issue}')}")
            print()

    def _render_pci_devices(self, devices):
        """Render detailed PCI device list."""
        print(self.separator())
        print(self.bold("  🖥️ PCI设备详情"))
        print()
        for i, d in enumerate(devices, 1):
            name = d.device_name or d.bus
            score_color = self._health_color(d.health_status)
            print(f"  {self.c('bright_magenta', f'[{i}]')} {self.bold(name)}")
            if d.vendor_name:
                print(f"      厂商: {d.vendor_name}")
            if d.class_name:
                print(f"      类别: {d.class_name}")
            if d.driver:
                print(f"      驱动: {d.driver}")
            if d.capabilities:
                print(f"      功能: {', '.join(d.capabilities)}")
            print(f"      健康度: {self.c(score_color, str(d.health_score))}/100 "
                  f"({d.health_status})")
            for issue in d.issues:
                print(f"      {self.c('yellow', f'⚠ {issue}')}")
            print()

    def _render_storage_devices(self, devices):
        """Render detailed storage device list."""
        print(self.separator())
        print(self.bold("  💾 存储设备详情"))
        print()
        for i, d in enumerate(devices, 1):
            name = d.model or d.name
            score_color = self._health_color(d.health_status)
            disk_type = "HDD" if d.rotational else "SSD"
            print(f"  {self.c('bright_green', f'[{i}]')} {self.bold(name)}")
            print(f"      设备: {d.name}  |  "
                  f"容量: {format_bytes(d.size)}  |  "
                  f"类型: {disk_type}")
            if d.vendor:
                print(f"      厂商: {d.vendor}")
            if d.connection_type:
                print(f"      接口: {d.connection_type}")
            if d.filesystem:
                print(f"      文件系统: {d.filesystem}")
            if d.mount_point:
                print(f"      挂载点: {d.mount_point}")
            print(f"      健康度: {self.c(score_color, str(d.health_score))}/100 "
                  f"({d.health_status})")
            for issue in d.issues:
                print(f"      {self.c('yellow', f'⚠ {issue}')}")
            print()

    def _render_network_devices(self, devices):
        """Render detailed network device list."""
        print(self.separator())
        print(self.bold("  🌐 网络设备详情"))
        print()
        for i, d in enumerate(devices, 1):
            status_icon = "🟢" if d.link_status == "up" else "🔴"
            score_color = self._health_color(d.health_status)
            print(f"  {self.c('bright_blue', f'[{i}]')} {status_icon} {self.bold(d.interface)}")
            print(f"      类型: {d.type}  |  "
                  f"MAC: {d.mac_address or 'N/A'}")
            if d.ip_address:
                print(f"      IP: {d.ip_address}")
            if d.speed:
                print(f"      速度: {d.speed}")
            if d.connection_type:
                print(f"      连接: {d.connection_type}")
            if d.driver:
                print(f"      驱动: {d.driver}")
            print(f"      健康度: {self.c(score_color, str(d.health_score))}/100 "
                  f"({d.health_status})")
            for issue in d.issues:
                print(f"      {self.c('yellow', f'⚠ {issue}')}")
            print()

    def _render_display_devices(self, devices):
        """Render detailed display device list."""
        print(self.separator())
        print(self.bold("  📺 显示设备详情"))
        print()
        for i, d in enumerate(devices, 1):
            name = d.model or d.name
            score_color = self._health_color(d.health_status)
            print(f"  {self.c('bright_yellow', f'[{i}]')} {self.bold(name)}")
            if d.vendor:
                print(f"      厂商: {d.vendor}")
            if d.resolution:
                print(f"      分辨率: {d.resolution}")
            if d.refresh_rate:
                print(f"      刷新率: {d.refresh_rate}")
            if d.connection_type:
                print(f"      连接: {d.connection_type}")
            if d.hdr_support:
                print(f"      HDR: 支持")
            print(f"      健康度: {self.c(score_color, str(d.health_score))}/100 "
                  f"({d.health_status})")
            for issue in d.issues:
                print(f"      {self.c('yellow', f'⚠ {issue}')}")
            print()

    def _render_warnings(self, warnings):
        """Render warning messages."""
        print(self.separator())
        print(self.c("bright_yellow", "  ⚠️  警告"))
        print()
        for warning in warnings:
            print(f"  {warning}")
        print()

    def _render_recommendations(self, recommendations):
        """Render recommendations."""
        print(self.separator())
        print(self.c("bright_green", "  💡 建议"))
        print()
        for rec in recommendations:
            print(f"  {rec}")
        print()

    def _health_color(self, status: str) -> str:
        """Get color for health status."""
        colors = {
            "excellent": "bright_green",
            "good": "bright_blue",
            "warning": "bright_yellow",
            "critical": "bright_red",
        }
        return colors.get(status, "white")
