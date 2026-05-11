"""
Report exporter - Multi-format report generation (JSON, HTML, Markdown).
"""

import json
from datetime import datetime
from typing import Optional
from .models import DiagnosticReport
from .platform_utils import format_bytes


class ReportExporter:
    """Exports diagnostic reports in multiple formats."""

    def __init__(self, report: DiagnosticReport):
        self.report = report

    def to_json(self) -> str:
        """
        Export report as JSON string.
        
        Returns:
            JSON formatted string
        """
        data = {
            "timestamp": self.report.timestamp,
            "hostname": self.report.hostname,
            "os_info": self.report.os_info,
            "overall_health_score": self.report.overall_health_score,
            "overall_health_status": self.report.overall_health_status,
            "summary": self.report.summary,
            "devices": {
                "usb": [self._usb_to_dict(d) for d in self.report.usb_devices],
                "pci": [self._pci_to_dict(d) for d in self.report.pci_devices],
                "storage": [self._storage_to_dict(d) for d in self.report.storage_devices],
                "network": [self._network_to_dict(d) for d in self.report.network_devices],
                "display": [self._display_to_dict(d) for d in self.report.display_devices],
            },
            "warnings": self.report.warnings,
            "recommendations": self.report.recommendations,
        }
        return json.dumps(data, indent=2, ensure_ascii=False, default=str)

    def to_markdown(self) -> str:
        """
        Export report as Markdown string.
        
        Returns:
            Markdown formatted string
        """
        lines = []
        lines.append("# 🔍 HardLens 硬件诊断报告")
        lines.append("")
        lines.append(f"**生成时间**: {self.report.timestamp}")
        lines.append(f"**主机名**: {self.report.hostname}")
        lines.append(f"**操作系统**: {self.report.os_info.get('system', 'Unknown')} "
                     f"{self.report.os_info.get('release', '')}")
        lines.append("")

        # Overall health
        score = self.report.overall_health_score
        status = self.report.overall_health_status
        status_emoji = {"excellent": "✨", "good": "👍", "warning": "⚠️", "critical": "🔴"}
        lines.append(f"## 📊 系统健康概览")
        lines.append("")
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|------|-----|")
        lines.append(f"| 整体健康度 | **{score}/100** {status_emoji.get(status, '')} |")
        lines.append(f"| USB设备 | {len(self.report.usb_devices)} 个 |")
        lines.append(f"| PCI设备 | {len(self.report.pci_devices)} 个 |")
        lines.append(f"| 存储设备 | {len(self.report.storage_devices)} 个 |")
        lines.append(f"| 网络设备 | {len(self.report.network_devices)} 个 |")
        lines.append(f"| 显示设备 | {len(self.report.display_devices)} 个 |")
        lines.append("")

        # Summary
        if self.report.summary:
            lines.append("## 📋 诊断摘要")
            lines.append("")
            for line in self.report.summary.split("\n"):
                lines.append(line)
            lines.append("")

        # USB Devices
        if self.report.usb_devices:
            lines.append("## 🔌 USB设备")
            lines.append("")
            for i, device in enumerate(self.report.usb_devices, 1):
                name = device.product_name or f"{device.vendor_id}:{device.product_id}"
                lines.append(f"### {i}. {name}")
                lines.append("")
                lines.append(f"- **厂商**: {device.vendor_name or 'Unknown'}")
                lines.append(f"- **设备ID**: {device.vendor_id}:{device.product_id}")
                if device.speed:
                    lines.append(f"- **速度**: {device.speed} Mbps")
                if device.connection_type:
                    lines.append(f"- **连接类型**: {device.connection_type}")
                if device.max_power:
                    lines.append(f"- **功耗**: {device.max_power}")
                if device.driver:
                    lines.append(f"- **驱动**: {device.driver}")
                if device.capabilities:
                    lines.append(f"- **功能**: {', '.join(device.capabilities)}")
                lines.append(f"- **健康度**: {device.health_score}/100 ({device.health_status})")
                if device.issues:
                    for issue in device.issues:
                        lines.append(f"  - ⚠️ {issue}")
                lines.append("")

        # Storage Devices
        if self.report.storage_devices:
            lines.append("## 💾 存储设备")
            lines.append("")
            for i, device in enumerate(self.report.storage_devices, 1):
                name = device.model or device.name
                lines.append(f"### {i}. {name}")
                lines.append("")
                lines.append(f"- **设备**: {device.name}")
                if device.vendor:
                    lines.append(f"- **厂商**: {device.vendor}")
                lines.append(f"- **容量**: {format_bytes(device.size)}")
                if device.connection_type:
                    lines.append(f"- **接口**: {device.connection_type}")
                lines.append(f"- **类型**: {'机械硬盘 (HDD)' if device.rotational else '固态硬盘 (SSD)'}")
                if device.filesystem:
                    lines.append(f"- **文件系统**: {device.filesystem}")
                if device.mount_point:
                    lines.append(f"- **挂载点**: {device.mount_point}")
                lines.append(f"- **健康度**: {device.health_score}/100 ({device.health_status})")
                if device.issues:
                    for issue in device.issues:
                        lines.append(f"  - ⚠️ {issue}")
                lines.append("")

        # Network Devices
        if self.report.network_devices:
            lines.append("## 🌐 网络设备")
            lines.append("")
            for i, device in enumerate(self.report.network_devices, 1):
                lines.append(f"### {i}. {device.interface}")
                lines.append("")
                lines.append(f"- **类型**: {device.type}")
                if device.mac_address:
                    lines.append(f"- **MAC地址**: {device.mac_address}")
                if device.ip_address:
                    lines.append(f"- **IP地址**: {device.ip_address}")
                if device.speed:
                    lines.append(f"- **速度**: {device.speed}")
                lines.append(f"- **状态**: {'🟢 已连接' if device.link_status == 'up' else '🔴 未连接'}")
                if device.connection_type:
                    lines.append(f"- **连接类型**: {device.connection_type}")
                lines.append(f"- **健康度**: {device.health_score}/100 ({device.health_status})")
                if device.issues:
                    for issue in device.issues:
                        lines.append(f"  - ⚠️ {issue}")
                lines.append("")

        # PCI Devices
        if self.report.pci_devices:
            lines.append("## 🖥️ PCI设备")
            lines.append("")
            for i, device in enumerate(self.report.pci_devices, 1):
                name = device.device_name or device.bus
                lines.append(f"### {i}. {name}")
                lines.append("")
                if device.vendor_name:
                    lines.append(f"- **厂商**: {device.vendor_name}")
                if device.class_name:
                    lines.append(f"- **类别**: {device.class_name}")
                if device.driver:
                    lines.append(f"- **驱动**: {device.driver}")
                if device.capabilities:
                    lines.append(f"- **功能**: {', '.join(device.capabilities)}")
                lines.append(f"- **健康度**: {device.health_score}/100 ({device.health_status})")
                if device.issues:
                    for issue in device.issues:
                        lines.append(f"  - ⚠️ {issue}")
                lines.append("")

        # Display Devices
        if self.report.display_devices:
            lines.append("## 📺 显示设备")
            lines.append("")
            for i, device in enumerate(self.report.display_devices, 1):
                name = device.model or device.name
                lines.append(f"### {i}. {name}")
                lines.append("")
                if device.vendor:
                    lines.append(f"- **厂商**: {device.vendor}")
                if device.resolution:
                    lines.append(f"- **分辨率**: {device.resolution}")
                if device.refresh_rate:
                    lines.append(f"- **刷新率**: {device.refresh_rate}")
                if device.connection_type:
                    lines.append(f"- **连接类型**: {device.connection_type}")
                if device.hdr_support:
                    lines.append(f"- **HDR**: 支持")
                lines.append(f"- **健康度**: {device.health_score}/100 ({device.health_status})")
                if device.issues:
                    for issue in device.issues:
                        lines.append(f"  - ⚠️ {issue}")
                lines.append("")

        # Warnings
        if self.report.warnings:
            lines.append("## ⚠️ 警告")
            lines.append("")
            for warning in self.report.warnings:
                lines.append(f"- {warning}")
            lines.append("")

        # Recommendations
        if self.report.recommendations:
            lines.append("## 💡 建议")
            lines.append("")
            for rec in self.report.recommendations:
                lines.append(f"- {rec}")
            lines.append("")

        lines.append("---")
        lines.append("*Generated by [HardLens](https://github.com/gitstq/HardLens) - "
                     "Lightweight Cross-Platform Hardware Device Intelligent Diagnostic Engine*")

        return "\n".join(lines)

    def to_html(self) -> str:
        """
        Export report as HTML string.
        
        Returns:
            HTML formatted string
        """
        score = self.report.overall_health_score
        status = self.report.overall_health_status

        # Determine health color
        if status == "excellent":
            health_color = "#22c55e"
        elif status == "good":
            health_color = "#3b82f6"
        elif status == "warning":
            health_color = "#f59e0b"
        else:
            health_color = "#ef4444"

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HardLens 硬件诊断报告 - {self.report.hostname}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            line-height: 1.6;
            padding: 2rem;
        }}
        .container {{ max-width: 1000px; margin: 0 auto; }}
        h1 {{
            font-size: 2rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .meta {{ color: #94a3b8; margin-bottom: 2rem; }}
        .health-card {{
            background: #1e293b;
            border-radius: 12px;
            padding: 2rem;
            margin-bottom: 2rem;
            border: 1px solid #334155;
        }}
        .health-score {{
            font-size: 3rem;
            font-weight: bold;
            color: {health_color};
        }}
        .health-label {{ color: #94a3b8; margin-bottom: 0.5rem; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
        }}
        .stat-item {{
            background: #0f172a;
            padding: 1rem;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-value {{ font-size: 1.5rem; font-weight: bold; color: #3b82f6; }}
        .stat-label {{ color: #94a3b8; font-size: 0.85rem; }}
        .section {{
            background: #1e293b;
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            border: 1px solid #334155;
        }}
        .section h2 {{
            font-size: 1.25rem;
            margin-bottom: 1rem;
            color: #f1f5f9;
        }}
        .device-card {{
            background: #0f172a;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.75rem;
            border-left: 3px solid #3b82f6;
        }}
        .device-name {{ font-weight: bold; color: #f1f5f9; margin-bottom: 0.25rem; }}
        .device-info {{ color: #94a3b8; font-size: 0.9rem; }}
        .device-info span {{ margin-right: 1rem; }}
        .health-badge {{
            display: inline-block;
            padding: 0.15rem 0.5rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: bold;
        }}
        .health-excellent {{ background: #064e3b; color: #34d399; }}
        .health-good {{ background: #1e3a5f; color: #60a5fa; }}
        .health-warning {{ background: #422006; color: #fbbf24; }}
        .health-critical {{ background: #450a0a; color: #f87171; }}
        .issue {{ color: #fbbf24; font-size: 0.85rem; margin-top: 0.25rem; }}
        .warning-section {{ border-left-color: #f59e0b; }}
        .recommendation-section {{ border-left-color: #22c55e; }}
        .footer {{
            text-align: center;
            color: #64748b;
            margin-top: 2rem;
            font-size: 0.85rem;
        }}
        .footer a {{ color: #3b82f6; text-decoration: none; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 HardLens 硬件诊断报告</h1>
        <p class="meta">
            {self.report.timestamp} | {self.report.hostname} |
            {self.report.os_info.get('system', '')} {self.report.os_info.get('release', '')}
        </p>

        <div class="health-card">
            <div class="health-label">系统整体健康度</div>
            <div class="health-score">{score}/100</div>
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">{len(self.report.usb_devices)}</div>
                    <div class="stat-label">🔌 USB设备</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{len(self.report.pci_devices)}</div>
                    <div class="stat-label">🖥️ PCI设备</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{len(self.report.storage_devices)}</div>
                    <div class="stat-label">💾 存储设备</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{len(self.report.network_devices)}</div>
                    <div class="stat-label">🌐 网络设备</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{len(self.report.display_devices)}</div>
                    <div class="stat-label">📺 显示设备</div>
                </div>
            </div>
        </div>
"""

        # Add device sections
        if self.report.usb_devices:
            html += '<div class="section"><h2>🔌 USB设备</h2>'
            for device in self.report.usb_devices:
                name = device.product_name or f"{device.vendor_id}:{device.product_id}"
                html += f"""
                <div class="device-card">
                    <div class="device-name">{name}</div>
                    <div class="device-info">
                        <span>厂商: {device.vendor_name or 'Unknown'}</span>
                        <span>ID: {device.vendor_id}:{device.product_id}</span>
                        <span>速度: {device.speed or 'N/A'} Mbps</span>
                        <span>类型: {device.connection_type or 'N/A'}</span>
                    </div>
                    <span class="health-badge health-{device.health_status}">{device.health_score}/100</span>
                </div>"""
            html += '</div>'

        if self.report.storage_devices:
            html += '<div class="section"><h2>💾 存储设备</h2>'
            for device in self.report.storage_devices:
                name = device.model or device.name
                html += f"""
                <div class="device-card">
                    <div class="device-name">{name}</div>
                    <div class="device-info">
                        <span>容量: {format_bytes(device.size)}</span>
                        <span>接口: {device.connection_type or 'N/A'}</span>
                        <span>类型: {'HDD' if device.rotational else 'SSD'}</span>
                        <span>文件系统: {device.filesystem or 'N/A'}</span>
                    </div>
                    <span class="health-badge health-{device.health_status}">{device.health_score}/100</span>
                </div>"""
            html += '</div>'

        if self.report.network_devices:
            html += '<div class="section"><h2>🌐 网络设备</h2>'
            for device in self.report.network_devices:
                status_icon = "🟢" if device.link_status == "up" else "🔴"
                html += f"""
                <div class="device-card">
                    <div class="device-name">{device.interface} {status_icon}</div>
                    <div class="device-info">
                        <span>类型: {device.type}</span>
                        <span>MAC: {device.mac_address or 'N/A'}</span>
                        <span>IP: {device.ip_address or 'N/A'}</span>
                        <span>速度: {device.speed or 'N/A'}</span>
                    </div>
                    <span class="health-badge health-{device.health_status}">{device.health_score}/100</span>
                </div>"""
            html += '</div>'

        if self.report.pci_devices:
            html += '<div class="section"><h2>🖥️ PCI设备</h2>'
            for device in self.report.pci_devices:
                name = device.device_name or device.bus
                html += f"""
                <div class="device-card">
                    <div class="device-name">{name}</div>
                    <div class="device-info">
                        <span>厂商: {device.vendor_name or 'Unknown'}</span>
                        <span>类别: {device.class_name or 'N/A'}</span>
                        <span>驱动: {device.driver or 'N/A'}</span>
                    </div>
                    <span class="health-badge health-{device.health_status}">{device.health_score}/100</span>
                </div>"""
            html += '</div>'

        if self.report.display_devices:
            html += '<div class="section"><h2>📺 显示设备</h2>'
            for device in self.report.display_devices:
                name = device.model or device.name
                html += f"""
                <div class="device-card">
                    <div class="device-name">{name}</div>
                    <div class="device-info">
                        <span>分辨率: {device.resolution or 'N/A'}</span>
                        <span>刷新率: {device.refresh_rate or 'N/A'}</span>
                        <span>连接: {device.connection_type or 'N/A'}</span>
                    </div>
                    <span class="health-badge health-{device.health_status}">{device.health_score}/100</span>
                </div>"""
            html += '</div>'

        # Warnings and recommendations
        if self.report.warnings:
            html += '<div class="section warning-section"><h2>⚠️ 警告</h2>'
            for warning in self.report.warnings:
                html += f'<div class="issue">• {warning}</div>'
            html += '</div>'

        if self.report.recommendations:
            html += '<div class="section recommendation-section"><h2>💡 建议</h2>'
            for rec in self.report.recommendations:
                html += f'<div class="device-info" style="margin:0.25rem 0">• {rec}</div>'
            html += '</div>'

        html += """
        <div class="footer">
            Generated by <a href="https://github.com/gitstq/HardLens">HardLens</a> -
            Lightweight Cross-Platform Hardware Device Intelligent Diagnostic Engine
        </div>
    </div>
</body>
</html>"""
        return html

    def _usb_to_dict(self, device) -> dict:
        return {
            "name": device.product_name or f"{device.vendor_id}:{device.product_id}",
            "vendor": device.vendor_name,
            "vendor_id": device.vendor_id,
            "product_id": device.product_id,
            "speed": device.speed,
            "connection_type": device.connection_type,
            "max_power": device.max_power,
            "driver": device.driver,
            "capabilities": device.capabilities,
            "health_score": device.health_score,
            "health_status": device.health_status,
            "issues": device.issues,
        }

    def _pci_to_dict(self, device) -> dict:
        return {
            "name": device.device_name or device.bus,
            "vendor": device.vendor_name,
            "class": device.class_name,
            "driver": device.driver,
            "bus": device.bus,
            "capabilities": device.capabilities,
            "health_score": device.health_score,
            "health_status": device.health_status,
            "issues": device.issues,
        }

    def _storage_to_dict(self, device) -> dict:
        return {
            "name": device.model or device.name,
            "device": device.name,
            "vendor": device.vendor,
            "size": device.size,
            "size_human": format_bytes(device.size),
            "interface": device.connection_type,
            "type": "HDD" if device.rotational else "SSD",
            "filesystem": device.filesystem,
            "mount_point": device.mount_point,
            "removable": device.removable,
            "health_score": device.health_score,
            "health_status": device.health_status,
            "issues": device.issues,
        }

    def _network_to_dict(self, device) -> dict:
        return {
            "interface": device.interface,
            "type": device.type,
            "mac_address": device.mac_address,
            "ip_address": device.ip_address,
            "speed": device.speed,
            "link_status": device.link_status,
            "connection_type": device.connection_type,
            "driver": device.driver,
            "rx_bytes": device.rx_bytes,
            "tx_bytes": device.tx_bytes,
            "health_score": device.health_score,
            "health_status": device.health_status,
            "issues": device.issues,
        }

    def _display_to_dict(self, device) -> dict:
        return {
            "name": device.model or device.name,
            "vendor": device.vendor,
            "resolution": device.resolution,
            "refresh_rate": device.refresh_rate,
            "connection_type": device.connection_type,
            "hdr_support": device.hdr_support,
            "dpi": device.dpi,
            "enabled": device.enabled,
            "primary": device.primary,
            "health_score": device.health_score,
            "health_status": device.health_status,
            "issues": device.issues,
        }
