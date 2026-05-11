"""
Diagnostic engine - Core orchestrator for hardware diagnostics.
Coordinates all detectors, computes health scores, and generates reports.
"""

from datetime import datetime
from typing import Optional
from .models import DiagnosticReport
from .usb_detector import USBDetector
from .pci_detector import PCIDetector
from .storage_detector import StorageDetector
from .network_detector import NetworkDetector
from .display_detector import DisplayDetector
from .health_engine import HealthScoringEngine
from .platform_utils import get_current_os_info


class DiagnosticEngine:
    """
    Core diagnostic engine that orchestrates all hardware detectors,
    computes health scores, and generates comprehensive reports.
    """

    def __init__(self):
        self.usb_detector = USBDetector()
        self.pci_detector = PCIDetector()
        self.storage_detector = StorageDetector()
        self.network_detector = NetworkDetector()
        self.display_detector = DisplayDetector()
        self.health_engine = HealthScoringEngine()

    def run_diagnostic(
        self,
        usb: bool = True,
        pci: bool = True,
        storage: bool = True,
        network: bool = True,
        display: bool = True,
    ) -> DiagnosticReport:
        """
        Run a complete hardware diagnostic scan.
        
        Args:
            usb: Whether to scan USB devices
            pci: Whether to scan PCI devices
            storage: Whether to scan storage devices
            network: Whether to scan network devices
            display: Whether to scan display devices
            
        Returns:
            Complete DiagnosticReport with all findings
        """
        report = DiagnosticReport()
        report.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report.os_info = get_current_os_info()
        report.hostname = report.os_info.get("hostname", "unknown")

        # Run all enabled detectors
        if usb:
            report.usb_devices = self.usb_detector.detect_all()

        if pci:
            report.pci_devices = self.pci_detector.detect_all()

        if storage:
            report.storage_devices = self.storage_detector.detect_all()

        if network:
            report.network_devices = self.network_detector.detect_all()

        if display:
            report.display_devices = self.display_detector.detect_all()

        # Compute overall health
        score, status = self.health_engine.compute_overall_health(report)
        report.overall_health_score = score
        report.overall_health_status = status

        # Generate warnings and recommendations
        report.warnings = self.health_engine.generate_warnings(report)
        report.recommendations = self.health_engine.generate_recommendations(report)
        report.summary = self.health_engine.generate_summary(report)

        return report

    def quick_scan(self) -> dict:
        """
        Perform a quick scan returning only device counts and health score.
        
        Returns:
            Dictionary with quick scan results
        """
        report = self.run_diagnostic()
        return {
            "health_score": report.overall_health_score,
            "health_status": report.overall_health_status,
            "device_counts": {
                "usb": len(report.usb_devices),
                "pci": len(report.pci_devices),
                "storage": len(report.storage_devices),
                "network": len(report.network_devices),
                "display": len(report.display_devices),
            },
            "total_devices": (
                len(report.usb_devices) +
                len(report.pci_devices) +
                len(report.storage_devices) +
                len(report.network_devices) +
                len(report.display_devices)
            ),
            "warning_count": len(report.warnings),
        }
