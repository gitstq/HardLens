"""
USB device detector - Cross-platform USB device enumeration and analysis.
Supports Linux (sysfs/lsusb), macOS (system_profiler/ioreg), and Windows (WMI/PnP).
"""

import os
import re
from typing import Optional
from .models import USBDevice, ConnectionType
from .platform_utils import detect_os, OSType, run_command, read_sysfs


# Common USB vendor ID to name mapping
USB_VENDORS = {
    "1d6b": "Linux Foundation",
    "046d": "Logitech",
    "04e8": "Samsung",
    "05ac": "Apple",
    "0781": "SanDisk",
    "0bda": "Realtek",
    "0cf3": "Qualcomm Atheros",
    "0e8d": "MediaTek",
    "13d3": "IMC Networks",
    "148f": "Ralink",
    "1546": "Amazon",
    "17ef": "Lenovo",
    "18d1": "Google",
    "1949": "Amazon Lab126",
    "1a40": "Terminus Technology",
    "1bcf": "Sunplus Innovation",
    "2109": "VIA Labs",
    "2207": "Fuzhou Rockchip",
    "2341": "Arduino",
    "2717": "Xiaomi",
    "2a70": "Google",
    "413c": "Dell",
    "8087": "Intel",
    "8564": "Transcend",
    "a4c4": "Google",
    "b055": "Google",
    "0483": "STMicroelectronics",
    "045e": "Microsoft",
    "0b05": "ASUS",
    "10ec": "Realtek",
    "1b1f": "Savage Xbox",
    "8088": "Intel",
}

# USB device class mapping
USB_CLASSES = {
    "00": "Defined at Interface level",
    "01": "Audio",
    "02": "Communications and CDC Control",
    "03": "Human Interface Device (HID)",
    "05": "Physical",
    "06": "Image",
    "07": "Printer",
    "08": "Mass Storage",
    "09": "Hub",
    "0a": "CDC-Data",
    "0b": "Smart Card",
    "0d": "Content Security",
    "0e": "Video",
    "0f": "Personal Healthcare",
    "10": "Audio/Video Devices",
    "11": "Billboard Device",
    "12": "USB Type-C Bridge",
    "dc": "Diagnostic Device",
    "e0": "Wireless Controller",
    "ef": "Miscellaneous",
    "fe": "Application Specific",
    "ff": "Vendor Specific",
}

# USB speed mapping
USB_SPEEDS = {
    "1.5": "Low Speed (1.5 Mbps) - USB 1.0",
    "12": "Full Speed (12 Mbps) - USB 1.1",
    "480": "High Speed (480 Mbps) - USB 2.0",
    "5000": "Super Speed (5 Gbps) - USB 3.0/3.1 Gen1",
    "10000": "Super Speed+ (10 Gbps) - USB 3.1 Gen2",
    "20000": "Super Speed+ (20 Gbps) - USB 3.2 Gen2x2",
}

# Known USB power values and their meanings
USB_POWER_RATINGS = {
    "usb2": {"max": 500, "unit": "mA", "watt": 2.5},
    "usb3": {"max": 900, "unit": "mA", "watt": 4.5},
    "usb_c_15w": {"max": 3000, "unit": "mA", "watt": 15},
    "usb_c_pd": {"max": 5000, "unit": "mA", "watt": 100},
}


class USBDetector:
    """Cross-platform USB device detector and analyzer."""

    def __init__(self):
        self.os_type = detect_os()
        self._usb_devices: list[USBDevice] = []

    def detect_all(self) -> list[USBDevice]:
        """
        Detect all connected USB devices.
        
        Returns:
            List of USBDevice objects with detailed information
        """
        if self.os_type == OSType.LINUX:
            self._usb_devices = self._detect_linux()
        elif self.os_type == OSType.MACOS:
            self._usb_devices = self._detect_macos()
        elif self.os_type == OSType.WINDOWS:
            self._usb_devices = self._detect_windows()
        else:
            self._usb_devices = []

        # Analyze health and capabilities for all devices
        for device in self._usb_devices:
            self._analyze_health(device)
            self._detect_capabilities(device)

        return self._usb_devices

    def _detect_linux(self) -> list[USBDevice]:
        """Detect USB devices on Linux using sysfs."""
        devices = []
        usb_base = "/sys/bus/usb/devices"

        if not os.path.exists(usb_base):
            # Fallback to lsusb
            return self._detect_linux_lsusb()

        for entry in os.listdir(usb_base):
            device_path = os.path.join(usb_base, entry)
            if not os.path.isdir(device_path):
                continue

            id_vendor = read_sysfs(os.path.join(device_path, "idVendor"))
            if not id_vendor:
                continue

            device = USBDevice()
            device.device_path = device_path
            device.vendor_id = id_vendor.lower()
            device.product_id = (read_sysfs(os.path.join(device_path, "idProduct")) or "").lower()
            device.vendor_name = USB_VENDORS.get(device.vendor_id, "")
            device.product_name = read_sysfs(os.path.join(device_path, "product")) or ""
            device.serial = read_sysfs(os.path.join(device_path, "serial")) or ""
            device.device_class = read_sysfs(os.path.join(device_path, "bDeviceClass")) or ""
            device.subclass = read_sysfs(os.path.join(device_path, "bDeviceSubClass")) or ""
            device.protocol = read_sysfs(os.path.join(device_path, "bDeviceProtocol")) or ""
            device.max_power = read_sysfs(os.path.join(device_path, "bMaxPower")) or ""
            device.speed = read_sysfs(os.path.join(device_path, "speed")) or ""
            device.driver = self._get_driver_name(device_path)
            device.bus = int(read_sysfs(os.path.join(device_path, "busnum")) or 0)
            device.device = int(read_sysfs(os.path.join(device_path, "devnum")) or 0)

            # Store raw info
            device.raw_info = {
                "idVendor": device.vendor_id,
                "idProduct": device.product_id,
                "bDeviceClass": device.device_class,
                "speed": device.speed,
                "bMaxPower": device.max_power,
                "busnum": device.bus,
                "devnum": device.device,
            }

            # Detect connection type
            device.connection_type = self._detect_connection_type(device)

            # Get class description
            class_desc = USB_CLASSES.get(device.device_class, "Unknown")
            if device.device_class == "09":
                device.product_name = device.product_name or "USB Hub"
            elif device.device_class == "03":
                device.product_name = device.product_name or "HID Device"

            devices.append(device)

        return devices

    def _detect_linux_lsusb(self) -> list[USBDevice]:
        """Fallback: Detect USB devices using lsusb command."""
        devices = []
        success, output = run_command("lsusb -v 2>/dev/null || lsusb 2>/dev/null")

        if not success or not output:
            return devices

        current_device = None

        for line in output.split('\n'):
            line = line.strip()

            # Parse device header: "Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub"
            match = re.match(r'Bus\s+(\d+)\s+Device\s+(\d+):\s+ID\s+([0-9a-fA-F]{4}):([0-9a-fA-F]{4})\s+(.*)', line)
            if match:
                if current_device:
                    devices.append(current_device)

                current_device = USBDevice()
                current_device.bus = int(match.group(1))
                current_device.device = int(match.group(2))
                current_device.vendor_id = match.group(3).lower()
                current_device.product_id = match.group(4).lower()
                desc = match.group(5).strip()
                current_device.vendor_name = USB_VENDORS.get(current_device.vendor_id, "")
                current_device.product_name = desc
                continue

            # Parse speed
            speed_match = re.match(r'bDeviceClass\s+.*', line)
            if current_device and "bcdUSB" in line:
                usb_ver = re.search(r'bcdUSB\s+(\S+)', line)
                if usb_ver:
                    current_device.raw_info["usb_version"] = usb_ver.group(1)

            # Parse max power
            if current_device and "bMaxPower" in line:
                power_match = re.search(r'bMaxPower\s+(\S+\s*\S*)', line)
                if power_match:
                    current_device.max_power = power_match.group(1)

            # Parse speed
            if current_device and "bMaxPacketSize0" in line:
                pass

        if current_device:
            devices.append(current_device)

        return devices

    def _detect_macos(self) -> list[USBDevice]:
        """Detect USB devices on macOS using system_profiler."""
        devices = []
        success, output = run_command("system_profiler SPUSBDataType -json 2>/dev/null")

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            usb_items = data.get("SPUSBDataType", [])
            for item in usb_items:
                self._parse_macos_usb_item(item, devices)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _parse_macos_usb_item(self, item: dict, devices: list, depth: int = 0):
        """Recursively parse macOS USB device tree."""
        device = USBDevice()
        device.vendor_id = item.get("vendor_id", "").lower().replace("0x", "")
        device.product_id = item.get("product_id", "").lower().replace("0x", "")
        device.vendor_name = item.get("manufacturer", "")
        device.product_name = item.get("_name", "")
        device.serial = item.get("serial_num", "")
        device.device_class = item.get("bcd_device", "")
        device.speed = item.get("device_speed", "")
        device.max_power = item.get("current_power_draw", "")
        device.connection_type = item.get("connection_type", "")

        # Map macOS speed values
        speed_map = {
            "up_to_480_mbit_sec": "480",
            "up_to_5_gbit_sec": "5000",
            "up_to_10_gbit_sec": "10000",
            "up_to_20_gbit_sec": "20000",
        }
        if device.speed in speed_map:
            device.speed = speed_map[device.speed]

        device.vendor_name = USB_VENDORS.get(device.vendor_id, device.vendor_name)

        if device.vendor_id and device.product_id:
            devices.append(device)

        # Recurse into child items
        for child in item.get("_items", []):
            self._parse_macos_usb_item(child, devices, depth + 1)

    def _detect_windows(self) -> list[USBDevice]:
        """Detect USB devices on Windows using WMI/PnP."""
        devices = []
        success, output = run_command(
            "powershell -Command \"Get-PnpDevice -Class 'USB','Ports','WPD' -ErrorAction SilentlyContinue | "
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
                device = USBDevice()
                device.product_name = item.get("FriendlyName", "")
                instance_id = item.get("InstanceId", "")

                # Extract vendor and product IDs from instance ID
                vid_match = re.search(r'VID_([0-9A-Fa-f]{4})', instance_id)
                pid_match = re.search(r'PID_([0-9A-Fa-f]{4})', instance_id)
                if vid_match:
                    device.vendor_id = vid_match.group(1).lower()
                if pid_match:
                    device.product_id = pid_match.group(1).lower()

                device.vendor_name = USB_VENDORS.get(device.vendor_id, "")
                device.device_class = item.get("Class", "")
                device.connection_type = "USB"

                if device.product_name:
                    devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _get_driver_name(self, device_path: str) -> str:
        """Get the driver name for a USB device on Linux."""
        driver_link = os.path.join(device_path, "driver")
        if os.path.exists(driver_link):
            try:
                return os.path.basename(os.readlink(driver_link))
            except OSError:
                pass
        return ""

    def _detect_connection_type(self, device: USBDevice) -> str:
        """Detect the physical connection type of a USB device."""
        speed = device.speed

        if not speed:
            return ConnectionType.UNKNOWN.value

        try:
            speed_val = float(speed)
        except (ValueError, TypeError):
            return ConnectionType.UNKNOWN.value

        if speed_val <= 12:
            return ConnectionType.USB_A.value
        elif speed_val <= 480:
            return ConnectionType.USB_A.value
        elif speed_val <= 5000:
            # Could be USB-A 3.0 or USB-C 3.0
            return ConnectionType.USB_C.value
        elif speed_val <= 10000:
            return ConnectionType.USB_C.value
        elif speed_val <= 20000:
            return ConnectionType.USB_C.value
        else:
            return ConnectionType.THUNDERBOLT.value

    def _analyze_health(self, device: USBDevice):
        """Analyze the health status of a USB device."""
        score = 100
        issues = []

        # Check speed
        if device.speed:
            try:
                speed_val = float(device.speed)
                if speed_val <= 12:
                    score -= 20
                    issues.append("Device running at Low/Full Speed (USB 1.x) - consider upgrading")
                elif speed_val <= 480:
                    score -= 5
                    issues.append("Device running at High Speed (USB 2.0)")
            except (ValueError, TypeError):
                pass

        # Check if no driver loaded
        if not device.driver and self.os_type == OSType.LINUX:
            score -= 30
            issues.append("No driver loaded for this device")

        # Check if vendor/product unknown
        if not device.vendor_name:
            score -= 5
            issues.append(f"Unknown vendor (ID: {device.vendor_id})")
        if not device.product_name:
            score -= 5
            issues.append(f"Unknown product (ID: {device.product_id})")

        # Check power consumption
        if device.max_power:
            power_match = re.search(r'(\d+)', device.max_power)
            if power_match:
                power_ma = int(power_match.group(1))
                if power_ma > 500:
                    issues.append(f"High power consumption: {device.max_power}")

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

    def _detect_capabilities(self, device: USBDevice):
        """Detect device capabilities based on class and protocol."""
        capabilities = []

        class_map = {
            "01": ["Audio playback", "Audio recording", "MIDI"],
            "02": ["Ethernet networking", "Modem", "OBEX"],
            "03": ["Keyboard", "Mouse", "Gamepad", "Touchpad"],
            "05": ["Force feedback", "Physical measurement"],
            "06": ["Image capture", "Scanner"],
            "07": ["Printing"],
            "08": ["Mass storage", "External drive", "Flash storage"],
            "09": ["Port expansion", "Power delivery"],
            "0e": ["Video capture", "Webcam", "Video output"],
            "0f": ["Health monitoring"],
            "11": ["Alternate mode notification"],
            "e0": ["Bluetooth", "Wi-Fi", "NFC"],
        }

        device_class = device.device_class
        if device_class in class_map:
            capabilities = class_map[device_class]

        # Special detection for hubs
        if device.device_class == "09":
            capabilities = ["Port expansion", "Power delivery", "USB charging"]

        # Detect charging capability
        if device.max_power:
            power_match = re.search(r'(\d+)', device.max_power)
            if power_match and int(power_match.group(1)) >= 500:
                if "USB charging" not in capabilities:
                    capabilities.append("USB charging")

        device.capabilities = capabilities
