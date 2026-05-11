"""
Storage device detector - Cross-platform storage device enumeration and analysis.
Supports Linux (/sys/block, lsblk), macOS (diskutil), and Windows (WMI).
"""

import re
from typing import Optional
from .models import StorageDevice
from .platform_utils import detect_os, OSType, run_command, read_sysfs, format_bytes


class StorageDetector:
    """Cross-platform storage device detector and analyzer."""

    def __init__(self):
        self.os_type = detect_os()
        self._storage_devices: list[StorageDevice] = []

    def detect_all(self) -> list[StorageDevice]:
        """
        Detect all storage devices.
        
        Returns:
            List of StorageDevice objects with detailed information
        """
        if self.os_type == OSType.LINUX:
            self._storage_devices = self._detect_linux()
        elif self.os_type == OSType.MACOS:
            self._storage_devices = self._detect_macos()
        elif self.os_type == OSType.WINDOWS:
            self._storage_devices = self._detect_windows()
        else:
            self._storage_devices = []

        for device in self._storage_devices:
            self._analyze_health(device)

        return self._storage_devices

    def _detect_linux(self) -> list[StorageDevice]:
        """Detect storage devices on Linux."""
        devices = []

        # Method 1: Parse lsblk output
        success, output = run_command("lsblk -b -P -o NAME,SIZE,TYPE,MODEL,VENDOR,SERIAL,ROTA,RO,RM,MOUNTPOINT,FSTYPE,TRAN 2>/dev/null")
        if success and output:
            return self._parse_lsblk(output)

        # Method 2: Read from /sys/block
        block_path = "/sys/block"
        if not os.path.exists(block_path):
            return devices

        # Import os here since it's used
        import os
        for entry in os.listdir(block_path):
            device_path = os.path.join(block_path, entry)
            if not os.path.isdir(device_path):
                continue

            device = StorageDevice()
            device.name = entry
            device.model = read_sysfs(os.path.join(device_path, "device/model")) or ""
            device.vendor = read_sysfs(os.path.join(device_path, "device/vendor")) or ""
            device.serial = read_sysfs(os.path.join(device_path, "device/serial")) or ""

            size_str = read_sysfs(os.path.join(device_path, "size"))
            if size_str:
                try:
                    device.size = int(size_str) * 512  # sectors to bytes
                except ValueError:
                    pass

            rotational = read_sysfs(os.path.join(device_path, "queue/rotational"))
            device.rotational = rotational == "1"

            read_only = read_sysfs(os.path.join(device_path, "ro"))
            device.read_only = read_only == "1"

            removable = read_sysfs(os.path.join(device_path, "removable"))
            device.removable = removable == "1"

            device.connection_type = self._detect_interface(device_path)

            devices.append(device)

        return devices

    def _parse_lsblk(self, output: str) -> list[StorageDevice]:
        """Parse lsblk -P output."""
        devices = []
        seen_names = set()

        for line in output.split('\n'):
            line = line.strip()
            if not line:
                continue

            params = {}
            for match in re.finditer(r'(\w+)="([^"]*)"', line):
                params[match.group(1)] = match.group(2)

            name = params.get("NAME", "")
            dev_type = params.get("TYPE", "")

            # Skip partitions, only keep disks
            if dev_type != "disk":
                continue

            # Avoid duplicates
            if name in seen_names:
                continue
            seen_names.add(name)

            device = StorageDevice()
            device.name = name
            device.model = params.get("MODEL", "")
            device.vendor = params.get("VENDOR", "").strip()
            device.serial = params.get("SERIAL", "")
            device.filesystem = params.get("FSTYPE", "")
            device.mount_point = params.get("MOUNTPOINT", "")
            device.connection_type = params.get("TRAN", "")

            size_str = params.get("SIZE", "0")
            try:
                device.size = int(size_str)
            except ValueError:
                device.size = 0

            device.rotational = params.get("ROTA", "0") == "1"
            device.read_only = params.get("RO", "0") == "1"
            device.removable = params.get("RM", "0") == "1"

            # Determine interface type
            if not device.connection_type:
                if device.rotational:
                    device.connection_type = "SATA"
                else:
                    device.connection_type = "NVMe"

            devices.append(device)

        return devices

    def _detect_interface(self, device_path: str) -> str:
        """Detect storage interface type from sysfs."""
        import os
        # Check for NVMe
        if "nvme" in device_path:
            return "NVMe"

        # Check for SCSI/SATA
        subsystem_link = os.path.join(device_path, "device/subsystem")
        if os.path.exists(subsystem_link):
            try:
                subsystem = os.path.basename(os.readlink(subsystem_link))
                if subsystem == "ata":
                    return "SATA"
                elif subsystem == "scsi":
                    return "SCSI"
                elif subsystem == "virtio":
                    return "VirtIO"
                elif subsystem == "mmc":
                    return "eMMC/SD"
            except OSError:
                pass

        return "Unknown"

    def _detect_macos(self) -> list[StorageDevice]:
        """Detect storage devices on macOS."""
        devices = []
        success, output = run_command("diskutil list -plist external 2>/dev/null")

        if not success:
            success, output = run_command("system_profiler SPStorageDataType -json 2>/dev/null")
            if success and output:
                return self._parse_macos_system_profiler(output)
            return devices

        # Parse diskutil output
        try:
            import plistlib
            data = plistlib.loads(output.encode())
            disks = data.get("AllDisksAndPartitions", [])
            for disk in disks:
                device = StorageDevice()
                device.name = disk.get("DeviceIdentifier", "")
                device.size = disk.get("Size", 0)
                device.connection_type = disk.get("BusProtocol", "")
                device.vendor = disk.get("VolumeName", "")
                devices.append(device)
        except Exception:
            pass

        return devices

    def _parse_macos_system_profiler(self, output: str) -> list[StorageDevice]:
        """Parse macOS system_profiler storage output."""
        devices = []
        try:
            import json
            data = json.loads(output)
            storage_items = data.get("SPStorageDataType", [])

            for item in storage_items:
                device = StorageDevice()
                device.name = item.get("_name", "")
                device.model = item.get("physical_drive", {}).get("device_model", "")
                device.vendor = item.get("physical_drive", {}).get("device_vendor", "")
                device.size = item.get("size_in_bytes", 0)
                device.connection_type = item.get("physical_drive", {}).get("connection_type", "")
                device.filesystem = item.get("file_system", "")
                device.mount_point = item.get("mount_point", "")
                device.removable = item.get("removable", False)
                device.rotational = item.get("physical_drive", {}).get("rotational", False)
                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _detect_windows(self) -> list[StorageDevice]:
        """Detect storage devices on Windows using WMI."""
        devices = []
        success, output = run_command(
            "powershell -Command \"Get-PhysicalDisk | Select-Object FriendlyName, MediaType, BusType, "
            "SerialNumber, Size, HealthStatus, OperationalStatus | ConvertTo-Json -Depth 2\" 2>/dev/null"
        )

        if not success or not output:
            return devices

        try:
            import json
            data = json.loads(output)
            if isinstance(data, dict):
                data = [data]

            for item in data:
                device = StorageDevice()
                device.model = item.get("FriendlyName", "")
                device.serial = item.get("SerialNumber", "")
                device.size = item.get("Size", 0)
                device.connection_type = item.get("BusType", "")

                media_type = item.get("MediaType", "")
                device.rotational = media_type.lower() == "hdd" if media_type else False

                health = item.get("HealthStatus", "")
                if health == "Healthy":
                    device.health_status = "excellent"
                elif health == "Warning":
                    device.health_status = "warning"

                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _analyze_health(self, device: StorageDevice):
        """Analyze storage device health."""
        score = 100
        issues = []

        # Check if very small (likely a boot partition or special device)
        if device.size > 0 and device.size < 1024 * 1024 * 1024:  # < 1GB
            score -= 10
            issues.append("Very small storage device")

        # Check if read-only
        if device.read_only:
            score -= 20
            issues.append("Device is read-only")

        # Check if removable
        if device.removable:
            score -= 5
            issues.append("Removable device - may be disconnected")

        # Check if no filesystem
        if not device.filesystem and device.size > 0:
            issues.append("No filesystem detected - device may need formatting")

        # Check interface type
        if device.connection_type == "USB":
            score -= 10
            issues.append("USB-connected storage - slower than internal interfaces")

        # Check size and give context
        if device.size > 0:
            if device.size < 128 * 1024**3:
                issues.append(f"Small capacity ({format_bytes(device.size)})")
            elif device.size > 16 * 1024**4:
                issues.append(f"Large capacity ({format_bytes(device.size)})")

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


# Need os import at module level
import os
