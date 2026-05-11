"""
Display device detector - Cross-platform display/monitor enumeration and analysis.
Supports Linux (xrandr/sysfs), macOS (system_profiler), and Windows (WMI).
"""

import re
import os
from typing import Optional
from .models import DisplayDevice
from .platform_utils import detect_os, OSType, run_command


class DisplayDetector:
    """Cross-platform display device detector and analyzer."""

    def __init__(self):
        self.os_type = detect_os()
        self._display_devices: list[DisplayDevice] = []

    def detect_all(self) -> list[DisplayDevice]:
        """
        Detect all display devices.
        
        Returns:
            List of DisplayDevice objects with detailed information
        """
        if self.os_type == OSType.LINUX:
            self._display_devices = self._detect_linux()
        elif self.os_type == OSType.MACOS:
            self._display_devices = self._detect_macos()
        elif self.os_type == OSType.WINDOWS:
            self._display_devices = self._detect_windows()
        else:
            self._display_devices = []

        for device in self._display_devices:
            self._analyze_health(device)

        return self._display_devices

    def _detect_linux(self) -> list[DisplayDevice]:
        """Detect display devices on Linux."""
        devices = []

        # Method 1: Try xrandr
        success, output = run_command("xrandr --query 2>/dev/null")
        if success and output:
            devices = self._parse_xrandr(output)
            if devices:
                return devices

        # Method 2: Try reading from DRM sysfs
        drm_path = "/sys/class/drm"
        if os.path.exists(drm_path):
            for entry in os.listdir(drm_path):
                if entry.startswith("card") and "-" in entry:
                    connector_path = os.path.join(drm_path, entry)
                    device = self._read_drm_connector(connector_path, entry)
                    if device:
                        devices.append(device)

        # Method 3: Try reading EDID from /sys
        edid_devices = self._detect_from_edid()
        for edid_dev in edid_devices:
            # Avoid duplicates
            if not any(d.name == edid_dev.name for d in devices):
                devices.append(edid_dev)

        return devices

    def _parse_xrandr(self, output: str) -> list[DisplayDevice]:
        """Parse xrandr output."""
        devices = []
        current_device = None

        for line in output.split('\n'):
            line = line.strip()

            # Match connected display
            match = re.match(r'^(\S+)\s+connected\s+(primary\s+)?(\d+x\d+\+\d+\+\d+)?', line)
            if match:
                if current_device:
                    devices.append(current_device)

                current_device = DisplayDevice()
                current_device.name = match.group(1)
                current_device.enabled = True
                current_device.primary = match.group(2) is not None

                res = match.group(3)
                if res:
                    res_match = re.match(r'(\d+)x(\d+)', res)
                    if res_match:
                        current_device.resolution = f"{res_match.group(1)}x{res_match.group(2)}"

                # Detect connection type from interface name
                name_lower = current_device.name.lower()
                if "dp" in name_lower or "displayport" in name_lower:
                    current_device.connection_type = "DisplayPort"
                elif "hdmi" in name_lower:
                    current_device.connection_type = "HDMI"
                elif "vga" in name_lower:
                    current_device.connection_type = "VGA"
                elif "dvi" in name_lower:
                    current_device.connection_type = "DVI"
                elif "usb" in name_lower:
                    current_device.connection_type = "USB-C"
                else:
                    current_device.connection_type = "Unknown"
                continue

            # Match disconnected display
            match = re.match(r'^(\S+)\s+disconnected', line)
            if match:
                if current_device:
                    devices.append(current_device)
                current_device = DisplayDevice()
                current_device.name = match.group(1)
                current_device.enabled = False
                continue

            # Parse refresh rate
            if current_device and current_device.enabled:
                refresh_match = re.search(r'(\d+x\d+)\s+(\d+\.\d+)\*', line)
                if refresh_match and not current_device.refresh_rate:
                    current_device.resolution = refresh_match.group(1)
                    current_device.refresh_rate = f"{refresh_match.group(2)} Hz"

        if current_device:
            devices.append(current_device)

        return devices

    def _read_drm_connector(self, connector_path: str, name: str) -> Optional[DisplayDevice]:
        """Read display info from DRM connector sysfs."""
        from .platform_utils import read_sysfs

        status = read_sysfs(os.path.join(connector_path, "status"))
        if status != "connected":
            return None

        device = DisplayDevice()
        device.name = name
        device.enabled = True

        # Read EDID
        edid_path = os.path.join(connector_path, "edid")
        if os.path.exists(edid_path):
            edid_info = self._parse_edid_file(edid_path)
            if edid_info:
                device.vendor = edid_info.get("vendor", "")
                device.model = edid_info.get("model", "")
                device.serial = edid_info.get("serial", "")
                if edid_info.get("width") and edid_info.get("height"):
                    device.resolution = f"{edid_info['width']}x{edid_info['height']}"
                device.physical_width = edid_info.get("physical_width", 0)
                device.physical_height = edid_info.get("physical_height", 0)

        # Detect connection type from name
        name_lower = name.lower()
        if "dp" in name_lower:
            device.connection_type = "DisplayPort"
        elif "hdmi" in name_lower:
            device.connection_type = "HDMI"
        elif "vga" in name_lower:
            device.connection_type = "VGA"
        else:
            device.connection_type = "Unknown"

        return device

    def _detect_from_edid(self) -> list[DisplayDevice]:
        """Detect displays from EDID data in sysfs."""
        devices = []
        drm_path = "/sys/class/drm"

        if not os.path.exists(drm_path):
            return devices

        for entry in os.listdir(drm_path):
            edid_path = os.path.join(drm_path, entry, "edid")
            if not os.path.exists(edid_path):
                continue

            edid_info = self._parse_edid_file(edid_path)
            if edid_info:
                device = DisplayDevice()
                device.name = entry
                device.vendor = edid_info.get("vendor", "")
                device.model = edid_info.get("model", "")
                device.serial = edid_info.get("serial", "")
                if edid_info.get("width") and edid_info.get("height"):
                    device.resolution = f"{edid_info['width']}x{edid_info['height']}"
                device.physical_width = edid_info.get("physical_width", 0)
                device.physical_height = edid_info.get("physical_height", 0)
                device.enabled = True
                devices.append(device)

        return devices

    def _parse_edid_file(self, edid_path: str) -> Optional[dict]:
        """Parse EDID binary file for display information."""
        try:
            with open(edid_path, 'rb') as f:
                edid = f.read()

            if len(edid) < 128:
                return None

            # Parse manufacturer (bytes 8-9)
            mfg_bytes = edid[8:10]
            mfg = ((mfg_bytes[0] & 0x7C) >> 2) + 64
            mfg2 = ((mfg_bytes[0] & 0x03) << 3) + ((mfg_bytes[1] & 0xE0) >> 5) + 64
            mfg3 = (mfg_bytes[1] & 0x1F) + 64
            vendor = chr(mfg) + chr(mfg2) + chr(mfg3)

            # Parse product code (bytes 10-11)
            product_code = edid[10] | (edid[11] << 8)

            # Parse serial number (bytes 12-15)
            serial = edid[12] | (edid[13] << 8) | (edid[14] << 16) | (edid[15] << 24)

            # Parse display parameters (bytes 38-39, 54-55)
            width_cm = edid[21]
            height_cm = edid[22]

            # Parse detailed timing (bytes 38-53 for first detailed timing)
            # Pixel clock (bytes 2-5 of detailed timing, offset 54)
            pixel_clock = edid[54] | (edid[55] << 8)
            if pixel_clock > 0:
                h_active = edid[56] | ((edid[58] & 0xF0) << 4)
                v_active = edid[59] | ((edid[61] & 0xF0) << 4)
            else:
                h_active = 0
                v_active = 0

            return {
                "vendor": vendor,
                "model": f"Monitor (0x{product_code:04X})",
                "serial": str(serial),
                "width": h_active,
                "height": v_active,
                "physical_width": width_cm,
                "physical_height": height_cm,
            }
        except (IOError, OSError, IndexError):
            return None

    def _detect_macos(self) -> list[DisplayDevice]:
        """Detect display devices on macOS."""
        devices = []
        success, output = run_command("system_profiler SPDisplaysDataType -json 2>/dev/null")

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            display_items = data.get("SPDisplaysDataType", [])

            for item in display_items:
                device = DisplayDevice()
                device.vendor = item.get("vendor", "")
                device.model = item.get("_name", "")
                device.serial = item.get("spdisplays_serial", "")
                device.connection_type = item.get("spdisplays_connection_type", "")

                # Resolution
                resolution = item.get("_spdisplays_resolution", {})
                if isinstance(resolution, dict):
                    device.resolution = f"{resolution.get('cw', 0)}x{resolution.get('ch', 0)}"
                elif isinstance(resolution, str):
                    device.resolution = resolution

                # Refresh rate
                if isinstance(resolution, dict):
                    refresh = resolution.get("rate", 0)
                    if refresh:
                        device.refresh_rate = f"{refresh} Hz"

                # Color depth
                device.color_depth = item.get("spdisplays_depth", "")

                # HDR support
                device.hdr_support = item.get("spdisplays_high_dynamic_range", False)

                # Physical size
                device.physical_width = item.get("spdisplays_display_size_width", 0)
                device.physical_height = item.get("spdisplays_display_size_height", 0)

                # Primary display
                device.primary = item.get("spdisplays_main", False)

                # Calculate DPI
                if device.physical_width > 0 and device.resolution:
                    try:
                        w_pixels = int(device.resolution.split("x")[0])
                        device.dpi = int(w_pixels / (device.physical_width / 2.54))
                    except (ValueError, ZeroDivisionError, IndexError):
                        pass

                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _detect_windows(self) -> list[DisplayDevice]:
        """Detect display devices on Windows."""
        devices = []
        success, output = run_command(
            "powershell -Command \"Get-CimInstance -ClassName Win32_DesktopMonitor | "
            "Select-Object Name, MonitorType, ScreenWidth, ScreenHeight, PixelsPerXLogicalInch, "
            "PNPDeviceID | ConvertTo-Json -Depth 2\" 2>/dev/null"
        )

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            if isinstance(data, dict):
                data = [data]

            for item in data:
                device = DisplayDevice()
                device.model = item.get("Name", "")
                device.vendor = item.get("MonitorType", "")
                width = item.get("ScreenWidth", 0)
                height = item.get("ScreenHeight", 0)
                if width and height:
                    device.resolution = f"{width}x{height}"
                device.dpi = item.get("PixelsPerXLogicalInch", 0)
                device.enabled = True

                # Try to get more info from WMI monitor
                pnp_id = item.get("PNPDeviceID", "")
                if pnp_id:
                    device.connection_type = self._detect_connection_from_pnpid(pnp_id)

                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _detect_connection_from_pnpid(self, pnp_id: str) -> str:
        """Detect display connection type from PnP device ID."""
        pnp_lower = pnp_id.lower()
        if "displayport" in pnp_lower:
            return "DisplayPort"
        elif "hdmi" in pnp_lower:
            return "HDMI"
        elif "vga" in pnp_lower:
            return "VGA"
        elif "dvi" in pnp_lower:
            return "DVI"
        return "Unknown"

    def _analyze_health(self, device: DisplayDevice):
        """Analyze display device health."""
        score = 100
        issues = []

        # Check if disabled
        if not device.enabled:
            score -= 50
            issues.append("Display is disabled")

        # Check resolution
        if device.resolution:
            try:
                width = int(device.resolution.split("x")[0])
                if width < 1920:
                    score -= 15
                    issues.append(f"Low resolution: {device.resolution}")
                elif width >= 3840:
                    issues.append(f"High resolution (4K+): {device.resolution}")
            except (ValueError, IndexError):
                pass
        else:
            score -= 20
            issues.append("Resolution not detected")

        # Check if unknown connection type
        if not device.connection_type or device.connection_type == "Unknown":
            score -= 5
            issues.append("Connection type not detected")

        # Check HDR
        if device.hdr_support:
            issues.append("HDR capable display")

        # Check DPI
        if device.dpi > 0:
            if device.dpi >= 200:
                issues.append(f"High DPI display: {device.dpi} DPI")
            elif device.dpi < 100:
                issues.append(f"Low DPI display: {device.dpi} DPI")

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
