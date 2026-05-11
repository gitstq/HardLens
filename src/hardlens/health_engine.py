"""
Health scoring engine - Computes health scores and generates recommendations.
"""

from typing import List
from .models import (
    DiagnosticReport, USBDevice, PCIDevice,
    StorageDevice, NetworkDevice, DisplayDevice
)


class HealthScoringEngine:
    """Computes overall health scores and generates recommendations."""

    def __init__(self):
        self.max_score = 100

    def compute_overall_health(self, report: DiagnosticReport) -> tuple:
        """
        Compute overall system health score from all device categories.
        
        Args:
            report: Complete diagnostic report
            
        Returns:
            Tuple of (score: int, status: str)
        """
        scores = []
        weights = {
            'usb': 0.15,
            'pci': 0.20,
            'storage': 0.25,
            'network': 0.25,
            'display': 0.15,
        }

        if report.usb_devices:
            usb_avg = sum(d.health_score for d in report.usb_devices) / len(report.usb_devices)
            scores.append((usb_avg, weights['usb']))

        if report.pci_devices:
            pci_avg = sum(d.health_score for d in report.pci_devices) / len(report.pci_devices)
            scores.append((pci_avg, weights['pci']))

        if report.storage_devices:
            storage_avg = sum(d.health_score for d in report.storage_devices) / len(report.storage_devices)
            scores.append((storage_avg, weights['storage']))

        if report.network_devices:
            net_avg = sum(d.health_score for d in report.network_devices) / len(report.network_devices)
            scores.append((net_avg, weights['network']))

        if report.display_devices:
            disp_avg = sum(d.health_score for d in report.display_devices) / len(report.display_devices)
            scores.append((disp_avg, weights['display']))

        if not scores:
            return 0, "unknown"

        # Calculate weighted average
        total_weight = sum(w for _, w in scores)
        weighted_score = sum(score * weight for score, weight in scores) / total_weight

        score = int(round(weighted_score))

        if score >= 90:
            status = "excellent"
        elif score >= 75:
            status = "good"
        elif score >= 60:
            status = "warning"
        else:
            status = "critical"

        return score, status

    def generate_warnings(self, report: DiagnosticReport) -> List[str]:
        """Generate warning messages for detected issues."""
        warnings = []

        # USB warnings
        for device in report.usb_devices:
            if device.health_status == "critical":
                warnings.append(
                    f"🔴 USB设备 [{device.product_name or device.vendor_id}:{device.product_id}] "
                    f"状态异常 (健康度: {device.health_score})"
                )
            for issue in device.issues:
                if "No driver" in issue or "Unknown" in issue:
                    warnings.append(f"⚠️  USB: {issue} ({device.product_name or device.vendor_id})")

        # PCI warnings
        for device in report.pci_devices:
            if device.health_status == "critical":
                warnings.append(
                    f"🔴 PCI设备 [{device.device_name or device.bus}] "
                    f"状态异常 (健康度: {device.health_score})"
                )
            for issue in device.issues:
                if "No driver" in issue:
                    warnings.append(f"⚠️  PCI: {issue} ({device.device_name})")

        # Storage warnings
        for device in report.storage_devices:
            if device.health_status == "critical":
                warnings.append(
                    f"🔴 存储设备 [{device.model or device.name}] "
                    f"状态异常 (健康度: {device.health_score})"
                )
            for issue in device.issues:
                if "read-only" in issue.lower():
                    warnings.append(f"⚠️  存储: {issue} ({device.model or device.name})")

        # Network warnings
        for device in report.network_devices:
            if device.health_status == "critical":
                warnings.append(
                    f"🔴 网络设备 [{device.interface}] "
                    f"状态异常 (健康度: {device.health_score})"
                )
            for issue in device.issues:
                if "DOWN" in issue or "errors" in issue.lower():
                    warnings.append(f"⚠️  网络: {issue} ({device.interface})")

        # Display warnings
        for device in report.display_devices:
            if device.health_status == "critical":
                warnings.append(
                    f"🔴 显示设备 [{device.model or device.name}] "
                    f"状态异常 (健康度: {device.health_score})"
                )

        return warnings

    def generate_recommendations(self, report: DiagnosticReport) -> List[str]:
        """Generate actionable recommendations based on diagnostic results."""
        recommendations = []

        # USB recommendations
        slow_usb = [d for d in report.usb_devices if d.speed and self._is_slow_usb(d.speed)]
        if slow_usb:
            recommendations.append(
                f"🔌 检测到 {len(slow_usb)} 个低速USB设备，建议连接到USB 3.0+端口以获得更好性能"
            )

        no_driver_pci = [d for d in report.pci_devices if not d.driver]
        if no_driver_pci:
            recommendations.append(
                f"🔧 检测到 {len(no_driver_pci)} 个PCI设备缺少驱动，建议安装对应驱动程序"
            )

        # Storage recommendations
        usb_storage = [d for d in report.storage_devices if d.connection_type == "USB"]
        if usb_storage:
            recommendations.append(
                "💾 检测到USB存储设备，建议定期备份重要数据"
            )

        small_storage = [d for d in report.storage_devices
                        if d.size > 0 and d.size < 128 * 1024**3]
        if small_storage:
            recommendations.append(
                "📊 检测到小容量存储设备，建议升级到更大容量以提高系统性能"
            )

        # Network recommendations
        down_interfaces = [d for d in report.network_devices if d.link_status != "up"]
        if down_interfaces:
            recommendations.append(
                f"🌐 检测到 {len(down_interfaces)} 个网络接口处于关闭状态，请检查网线或无线连接"
            )

        error_interfaces = [d for d in report.network_devices
                          if d.rx_errors > 0 or d.tx_errors > 0]
        if error_interfaces:
            recommendations.append(
                "📡 检测到网络传输错误，建议检查网线质量或更换网络设备"
            )

        # Display recommendations
        low_res = [d for d in report.display_devices
                  if d.resolution and self._is_low_resolution(d.resolution)]
        if low_res:
            recommendations.append(
                "🖥️ 检测到低分辨率显示器，建议升级到1080p或更高分辨率"
            )

        unknown_conn = [d for d in report.display_devices
                       if d.connection_type == "Unknown"]
        if unknown_conn:
            recommendations.append(
                "📺 部分显示器连接类型未检测到，建议检查显示器连接线"
            )

        if not recommendations:
            recommendations.append("✅ 所有硬件设备运行正常，无需额外操作")

        return recommendations

    def generate_summary(self, report: DiagnosticReport) -> str:
        """Generate a natural language summary of the diagnostic report."""
        parts = []

        # Device counts
        total_devices = (
            len(report.usb_devices) +
            len(report.pci_devices) +
            len(report.storage_devices) +
            len(report.network_devices) +
            len(report.display_devices)
        )

        parts.append(f"系统共检测到 {total_devices} 个硬件设备：")

        if report.usb_devices:
            parts.append(f"  • USB设备: {len(report.usb_devices)} 个")
        if report.pci_devices:
            parts.append(f"  • PCI设备: {len(report.pci_devices)} 个")
        if report.storage_devices:
            parts.append(f"  • 存储设备: {len(report.storage_devices)} 个")
        if report.network_devices:
            parts.append(f"  • 网络设备: {len(report.network_devices)} 个")
        if report.display_devices:
            parts.append(f"  • 显示设备: {len(report.display_devices)} 个")

        # Overall health
        score, status = self.compute_overall_health(report)
        status_map = {
            "excellent": "优秀 ✨",
            "good": "良好 👍",
            "warning": "需关注 ⚠️",
            "critical": "需立即处理 🔴",
        }
        parts.append(f"\n系统整体健康度: {score}/100 ({status_map.get(status, status)})")

        # Warning count
        warning_count = len(report.warnings)
        if warning_count > 0:
            parts.append(f"检测到 {warning_count} 个警告")
        else:
            parts.append("未检测到异常，所有设备运行正常")

        return "\n".join(parts)

    def _is_slow_usb(self, speed: str) -> bool:
        """Check if USB speed is considered slow."""
        try:
            speed_val = float(speed)
            return speed_val <= 480  # USB 2.0 or below
        except (ValueError, TypeError):
            return False

    def _is_low_resolution(self, resolution: str) -> bool:
        """Check if display resolution is considered low."""
        try:
            width = int(resolution.split("x")[0])
            return width < 1920
        except (ValueError, IndexError):
            return False
