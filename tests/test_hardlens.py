"""Unit tests for HardLens diagnostic engine."""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from hardlens.platform_utils import (
    detect_os, format_bytes, format_speed, get_current_os_info, OSType
)
from hardlens.models import (
    USBDevice, PCIDevice, StorageDevice, NetworkDevice,
    DisplayDevice, DiagnosticReport, DeviceCategory, HealthStatus
)
from hardlens.health_engine import HealthScoringEngine
from hardlens.report_exporter import ReportExporter
from hardlens.diagnostic_engine import DiagnosticEngine


class TestPlatformUtils(unittest.TestCase):
    """Test platform utility functions."""

    def test_detect_os(self):
        """Test OS detection."""
        os_type = detect_os()
        self.assertIsInstance(os_type, OSType)
        self.assertIn(os_type, [OSType.LINUX, OSType.MACOS, OSType.WINDOWS])

    def test_format_bytes(self):
        """Test byte formatting."""
        self.assertEqual(format_bytes(0), "0 B")
        self.assertEqual(format_bytes(100), "100 B")
        self.assertEqual(format_bytes(1024), "1.0 KB")
        self.assertEqual(format_bytes(1048576), "1.0 MB")
        self.assertEqual(format_bytes(1073741824), "1.0 GB")
        self.assertEqual(format_bytes(1099511627776), "1.0 TB")

    def test_format_speed(self):
        """Test speed formatting."""
        self.assertEqual(format_speed(0), "Unknown")
        self.assertEqual(format_speed(100), "100.0 bps")
        self.assertEqual(format_speed(1000), "1.0 Kbps")
        self.assertEqual(format_speed(1000000), "1.0 Mbps")
        self.assertEqual(format_speed(1000000000), "1.0 Gbps")

    def test_get_os_info(self):
        """Test OS info retrieval."""
        info = get_current_os_info()
        self.assertIsInstance(info, dict)
        self.assertIn("system", info)
        self.assertIn("python_version", info)
        self.assertIn("os_type", info)


class TestModels(unittest.TestCase):
    """Test data models."""

    def test_usb_device(self):
        """Test USB device model."""
        device = USBDevice(
            vendor_id="046d",
            product_id="c52b",
            vendor_name="Logitech",
            product_name="Unifying Receiver",
            speed="12",
        )
        self.assertEqual(device.vendor_id, "046d")
        self.assertEqual(device.product_id, "c52b")
        self.assertEqual(device.vendor_name, "Logitech")

    def test_storage_device(self):
        """Test storage device model."""
        device = StorageDevice(
            name="sda",
            model="Samsung SSD 870",
            size=500107862016,
            rotational=False,
            connection_type="SATA",
        )
        self.assertEqual(device.name, "sda")
        self.assertEqual(device.rotational, False)
        self.assertEqual(device.size, 500107862016)

    def test_network_device(self):
        """Test network device model."""
        device = NetworkDevice(
            interface="eth0",
            type="Ethernet",
            mac_address="00:11:22:33:44:55",
            ip_address="192.168.1.100",
            link_status="up",
        )
        self.assertEqual(device.interface, "eth0")
        self.assertEqual(device.link_status, "up")

    def test_diagnostic_report(self):
        """Test diagnostic report model."""
        report = DiagnosticReport()
        report.timestamp = "2026-05-11 12:00:00"
        report.hostname = "test-host"
        report.overall_health_score = 85
        report.overall_health_status = "good"
        self.assertEqual(report.overall_health_score, 85)


class TestHealthEngine(unittest.TestCase):
    """Test health scoring engine."""

    def setUp(self):
        self.engine = HealthScoringEngine()

    def test_empty_report(self):
        """Test scoring with empty report."""
        report = DiagnosticReport()
        score, status = self.engine.compute_overall_health(report)
        self.assertEqual(score, 0)
        self.assertEqual(status, "unknown")

    def test_single_usb_device(self):
        """Test scoring with single USB device."""
        report = DiagnosticReport()
        usb = USBDevice(vendor_name="Logitech", product_name="Mouse", health_score=90)
        report.usb_devices = [usb]
        score, status = self.engine.compute_overall_health(report)
        self.assertEqual(score, 90)
        self.assertEqual(status, "excellent")

    def test_mixed_health(self):
        """Test scoring with mixed health devices."""
        report = DiagnosticReport()
        report.storage_devices = [
            StorageDevice(name="sda", health_score=90),
            StorageDevice(name="sdb", health_score=80),
        ]
        score, status = self.engine.compute_overall_health(report)
        self.assertEqual(score, 85)
        self.assertEqual(status, "good")

    def test_generate_warnings(self):
        """Test warning generation."""
        report = DiagnosticReport()
        report.usb_devices = [
            USBDevice(
                vendor_id="1234", health_score=30, health_status="critical",
                issues=["Critical issue"]
            ),
        ]
        warnings = self.engine.generate_warnings(report)
        self.assertTrue(len(warnings) > 0)

    def test_generate_recommendations(self):
        """Test recommendation generation."""
        report = DiagnosticReport()
        report.usb_devices = [
            USBDevice(speed="12", product_name="Slow Device"),
        ]
        recs = self.engine.generate_recommendations(report)
        self.assertTrue(len(recs) > 0)

    def test_generate_summary(self):
        """Test summary generation."""
        report = DiagnosticReport()
        report.usb_devices = [USBDevice(product_name="Test USB")]
        report.network_devices = [NetworkDevice(interface="eth0")]
        report.overall_health_score = 85
        report.overall_health_status = "good"
        report.warnings = []
        summary = self.engine.generate_summary(report)
        self.assertIn("2", summary)
        # Summary includes overall health computed by the engine
        self.assertIn("健康度", summary)


class TestReportExporter(unittest.TestCase):
    """Test report exporter."""

    def setUp(self):
        self.report = DiagnosticReport()
        self.report.timestamp = "2026-05-11 12:00:00"
        self.report.hostname = "test-host"
        self.report.os_info = {"system": "Linux", "release": "5.15"}
        self.report.overall_health_score = 85
        self.report.overall_health_status = "good"
        self.report.usb_devices = [
            USBDevice(
                vendor_id="046d", product_id="c52b",
                vendor_name="Logitech", product_name="Mouse",
                speed="12", health_score=90, health_status="excellent",
            )
        ]
        self.report.storage_devices = [
            StorageDevice(
                name="sda", model="Samsung 870",
                size=500107862016, connection_type="SATA",
                rotational=False, health_score=85, health_status="good",
            )
        ]
        self.report.network_devices = [
            NetworkDevice(
                interface="eth0", type="Ethernet",
                mac_address="00:11:22:33:44:55",
                ip_address="192.168.1.100", link_status="up",
                health_score=95, health_status="excellent",
            )
        ]
        self.report.summary = "Test summary"
        self.report.warnings = []
        self.report.recommendations = ["Test recommendation"]

    def test_json_export(self):
        """Test JSON export."""
        exporter = ReportExporter(self.report)
        json_str = exporter.to_json()
        self.assertIn('"timestamp"', json_str)
        self.assertIn('"Logitech"', json_str)
        self.assertIn('"Samsung 870"', json_str)
        # Verify valid JSON
        import json
        data = json.loads(json_str)
        self.assertEqual(data["overall_health_score"], 85)

    def test_markdown_export(self):
        """Test Markdown export."""
        exporter = ReportExporter(self.report)
        md_str = exporter.to_markdown()
        self.assertIn("# 🔍 HardLens", md_str)
        self.assertIn("Logitech", md_str)
        self.assertIn("Samsung 870", md_str)
        self.assertIn("eth0", md_str)

    def test_html_export(self):
        """Test HTML export."""
        exporter = ReportExporter(self.report)
        html_str = exporter.to_html()
        self.assertIn("<!DOCTYPE html>", html_str)
        self.assertIn("HardLens", html_str)
        self.assertIn("Logitech", html_str)
        self.assertIn("</html>", html_str)


class TestDiagnosticEngine(unittest.TestCase):
    """Test diagnostic engine."""

    def test_run_diagnostic(self):
        """Test running a full diagnostic."""
        engine = DiagnosticEngine()
        report = engine.run_diagnostic()
        self.assertIsInstance(report, DiagnosticReport)
        self.assertIsNotNone(report.timestamp)
        self.assertGreaterEqual(report.overall_health_score, 0)
        self.assertLessEqual(report.overall_health_score, 100)

    def test_quick_scan(self):
        """Test quick scan."""
        engine = DiagnosticEngine()
        result = engine.quick_scan()
        self.assertIn("health_score", result)
        self.assertIn("device_counts", result)
        self.assertIn("total_devices", result)
        self.assertGreaterEqual(result["health_score"], 0)

    def test_selective_scan(self):
        """Test scanning only specific categories."""
        engine = DiagnosticEngine()
        report = engine.run_diagnostic(
            usb=True, pci=False, storage=False, network=False, display=False
        )
        # USB devices should be populated
        self.assertIsInstance(report.usb_devices, list)
        # Others should be empty
        self.assertEqual(len(report.pci_devices), 0)
        self.assertEqual(len(report.storage_devices), 0)
        self.assertEqual(len(report.network_devices), 0)
        self.assertEqual(len(report.display_devices), 0)


if __name__ == "__main__":
    unittest.main()
