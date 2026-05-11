"""
PCI device detector - Cross-platform PCI device enumeration and analysis.
Supports Linux (lspci/sysfs), macOS (system_profiler/ioreg), and Windows (WMI).
"""

import re
from typing import Optional
from .models import PCIDevice
from .platform_utils import detect_os, OSType, run_command, read_sysfs


# Common PCI vendor ID to name mapping
PCI_VENDORS = {
    "1002": "AMD",
    "10de": "NVIDIA",
    "8086": "Intel",
    "1022": "AMD",
    "144d": "Samsung",
    "15ad": "VMware",
    "1af4": "Virtio",
    "1234": "Technical Corp",
    "80ee": "VirtualBox",
    "106b": "Apple",
    "10ec": "Realtek",
    "1969": "Atheros",
    "168c": "Qualcomm Atheros",
    "14e4": "Broadcom",
    "11ab": "Marvell",
    "1959": "Western Digital",
    "1b36": "Red Hat",
    "5853": "XenSource",
    "19e5": "Huawei",
}

# PCI class mapping
PCI_CLASSES = {
    "0100": "SCSI storage controller",
    "0101": "IDE interface",
    "0102": "Floppy disk controller",
    "0105": "ATA/ATAPI controller",
    "0106": "SATA controller",
    "0107": "SAS controller",
    "0108": "NVMe controller",
    "0200": "Ethernet controller",
    "0280": "Network controller",
    "0300": "VGA compatible controller",
    "0301": "XGA compatible controller",
    "0302": "3D controller",
    "0400": "Multimedia audio controller",
    "0401": "Audio device",
    "0403": "Audio device",
    "0480": "Multimedia controller",
    "0600": "Host bridge",
    "0601": "ISA bridge",
    "0604": "PCI bridge",
    "0680": "Bridge",
    "0700": "Serial controller",
    "0701": "Parallel controller",
    "0800": "PIC",
    "0805": "IOMMU",
    "0c00": "FireWire (IEEE 1394)",
    "0c03": "USB controller",
    "0c05": "SMBus",
    "0d00": "Wireless controller",
    "0d11": "RFID controller",
    "1200": "Serial bus controller",
}


class PCIDetector:
    """Cross-platform PCI device detector and analyzer."""

    def __init__(self):
        self.os_type = detect_os()
        self._pci_devices: list[PCIDevice] = []

    def detect_all(self) -> list[PCIDevice]:
        """
        Detect all PCI devices.
        
        Returns:
            List of PCIDevice objects with detailed information
        """
        if self.os_type == OSType.LINUX:
            self._pci_devices = self._detect_linux()
        elif self.os_type == OSType.MACOS:
            self._pci_devices = self._detect_macos()
        elif self.os_type == OSType.WINDOWS:
            self._pci_devices = self._detect_windows()
        else:
            self._pci_devices = []

        # Analyze health for all devices
        for device in self._pci_devices:
            self._analyze_health(device)
            self._detect_capabilities(device)

        return self._pci_devices

    def _detect_linux(self) -> list[PCIDevice]:
        """Detect PCI devices on Linux using lspci."""
        devices = []
        success, output = run_command("lspci -vmm 2>/dev/null")

        if not success:
            success, output = run_command("lspci -v 2>/dev/null")
            if success:
                return self._parse_lspci_verbose(output)
            return devices

        return self._parse_lspci_vmm(output)

    def _parse_lspci_vmm(self, output: str) -> list[PCIDevice]:
        """Parse lspci -vmm output format."""
        devices = []
        current = {}

        for line in output.split('\n'):
            line = line.strip()
            if not line:
                if current.get("Slot"):
                    device = self._build_pci_device(current)
                    if device:
                        devices.append(device)
                current = {}
                continue

            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                current[key] = value

        # Don't forget the last device
        if current.get("Slot"):
            device = self._build_pci_device(current)
            if device:
                devices.append(device)

        return devices

    def _parse_lspci_verbose(self, output: str) -> list[PCIDevice]:
        """Parse lspci -v output format."""
        devices = []

        for line in output.split('\n'):
            # Match lines like: "00:00.0 Host bridge: Intel Corporation ..."
            match = re.match(r'^([0-9a-fA-F:.]+)\s+(.+?):\s+(.+)', line)
            if match:
                device = PCIDevice()
                device.bus = match.group(1)
                device.class_name = match.group(2).strip()
                full_desc = match.group(3).strip()

                # Try to extract vendor and device name
                parts = full_desc.split(' ', 1)
                if len(parts) >= 2:
                    device.vendor_name = parts[0]
                    device.device_name = parts[1]
                else:
                    device.device_name = full_desc

                devices.append(device)

        return devices

    def _build_pci_device(self, data: dict) -> Optional[PCIDevice]:
        """Build a PCIDevice from parsed lspci data."""
        device = PCIDevice()

        slot = data.get("Slot", "")
        if not slot:
            return None

        device.bus = slot
        device.vendor_name = data.get("Vendor", "")
        device.device_name = data.get("Device", "")
        device.class_name = data.get("Class", "")
        device.subsystem_vendor = data.get("SVendor", "")
        device.subsystem_device = data.get("SDevice", "")
        device.driver = data.get("Driver", "")
        device.irq = data.get("IRQ", "")
        device.raw_info = dict(data)

        # Extract vendor/device IDs from Rev or other fields
        rev = data.get("Rev", "")
        phy_slot = data.get("PhySlot", "")

        # Try to get IDs from sysfs
        if self.os_type == OSType.LINUX:
            sysfs_path = f"/sys/bus/pci/devices/{slot}"
            device.vendor_id = read_sysfs(f"{sysfs_path}/vendor") or ""
            device.device_id = read_sysfs(f"{sysfs_path}/device") or ""
            device.vendor_id = device.vendor_id.replace("0x", "").lower()
            device.device_id = device.device_id.replace("0x", "").lower()

            # Override vendor name with our database
            if device.vendor_id in PCI_VENDORS:
                device.vendor_name = PCI_VENDORS[device.vendor_id]

        return device

    def _detect_macos(self) -> list[PCIDevice]:
        """Detect PCI devices on macOS."""
        devices = []
        success, output = run_command("system_profiler SPPCIDataType -json 2>/dev/null")

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            pci_items = data.get("SPPCIDataType", [])

            for item in pci_items:
                device = PCIDevice()
                device.vendor_name = item.get("vendor", "")
                device.device_name = item.get("device_name", item.get("_name", ""))
                device.class_name = item.get("sppci_pci_class", "")
                device.bus = item.get("sppci_bus", "")
                device.driver = item.get("sppci_driver_name", "")
                device.raw_info = dict(item)
                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _detect_windows(self) -> list[PCIDevice]:
        """Detect PCI devices on Windows using WMI."""
        devices = []
        success, output = run_command(
            "powershell -Command \"Get-PnpDevice -Class 'PCI','Display','Net' -ErrorAction SilentlyContinue | "
            "Where-Object { $_.Status -eq 'OK' } | "
            "Select-Object FriendlyName, InstanceId, Status, Class | "
            "ConvertTo-Json -Depth 2\" 2>/dev/null"
        )

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            if isinstance(data, dict):
                data = [data]

            for item in data:
                device = PCIDevice()
                device.device_name = item.get("FriendlyName", "")
                instance_id = item.get("InstanceId", "")
                device.class_name = item.get("Class", "")
                device.bus = instance_id

                # Extract vendor ID
                vid_match = re.search(r'VEN_([0-9A-Fa-f]{4})', instance_id)
                if vid_match:
                    device.vendor_id = vid_match.group(1).lower()
                    device.vendor_name = PCI_VENDORS.get(device.vendor_id, "")

                if device.device_name:
                    devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _analyze_health(self, device: PCIDevice):
        """Analyze the health status of a PCI device."""
        score = 100
        issues = []

        # Check if no driver loaded
        if not device.driver and self.os_type == OSType.LINUX:
            score -= 40
            issues.append("No driver loaded - device may not function properly")

        # Check if vendor unknown
        if not device.vendor_name:
            score -= 10
            issues.append("Unknown vendor")

        # Check for known problematic classes
        if "VGA" in device.class_name or "3D" in device.class_name:
            if not device.driver:
                issues.append("GPU without driver - no graphics acceleration")

        device.health_score = max(0, min(100, score))
        device.issues = issues

        if device.health_score >= 90:
            device.health_status = "excellent"
        elif device.health_score >= 70:
            device.health_status = "good"
        elif device.health_score >= 50:
            device.health_status = "warning"
        else:
            device.health_status = "critical"

    def _detect_capabilities(self, device: PCIDevice):
        """Detect device capabilities based on class."""
        capabilities = []

        class_lower = device.class_name.lower() if device.class_name else ""

        if "vga" in class_lower or "3d" in class_lower or "display" in class_lower:
            capabilities = ["Graphics rendering", "Display output", "GPU computing"]
        elif "ethernet" in class_lower or "network" in class_lower:
            capabilities = ["Ethernet networking", "Wake-on-LAN", "VLAN"]
        elif "usb" in class_lower:
            capabilities = ["USB host", "USB charging", "USB data transfer"]
        elif "audio" in class_lower or "multimedia" in class_lower:
            capabilities = ["Audio playback", "Audio recording", "MIDI"]
        elif "sata" in class_lower or "nvme" in class_lower or "storage" in class_lower:
            capabilities = ["Storage interface", "Hot-plug support", "DMA"]
        elif "serial" in class_lower:
            capabilities = ["Serial communication"]
        elif "bridge" in class_lower:
            capabilities = ["Bus bridging", "Device enumeration"]
        elif "firewire" in class_lower:
            capabilities = ["High-speed serial bus", "Isochronous transfer"]
        elif "wireless" in class_lower:
            capabilities = ["Wireless networking", "Wi-Fi", "Bluetooth"]

        device.capabilities = capabilities
