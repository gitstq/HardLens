"""
Network device detector - Cross-platform network device enumeration and analysis.
Supports Linux (/sys/class/net, ip), macOS (ifconfig/networksetup), and Windows (WMI/netsh).
"""

import re
import os
from typing import Optional
from .models import NetworkDevice
from .platform_utils import detect_os, OSType, run_command, read_sysfs, format_bytes


class NetworkDetector:
    """Cross-platform network device detector and analyzer."""

    def __init__(self):
        self.os_type = detect_os()
        self._network_devices: list[NetworkDevice] = []

    def detect_all(self) -> list[NetworkDevice]:
        """
        Detect all network devices.
        
        Returns:
            List of NetworkDevice objects with detailed information
        """
        if self.os_type == OSType.LINUX:
            self._network_devices = self._detect_linux()
        elif self.os_type == OSType.MACOS:
            self._network_devices = self._detect_macos()
        elif self.os_type == OSType.WINDOWS:
            self._network_devices = self._detect_windows()
        else:
            self._network_devices = []

        for device in self._network_devices:
            self._analyze_health(device)

        return self._network_devices

    def _detect_linux(self) -> list[NetworkDevice]:
        """Detect network devices on Linux."""
        devices = []
        net_path = "/sys/class/net"

        if not os.path.exists(net_path):
            return devices

        for entry in os.listdir(net_path):
            device_path = os.path.join(net_path, entry)
            if not os.path.isdir(device_path):
                continue

            device = NetworkDevice()
            device.interface = entry
            device.type = self._get_device_type(device_path)
            device.mac_address = read_sysfs(os.path.join(device_path, "address")) or ""
            device.mtu = int(read_sysfs(os.path.join(device_path, "mtu")) or 1500)
            device.driver = self._get_net_driver(device_path)

            # Get operational state
            operstate = read_sysfs(os.path.join(device_path, "operstate"))
            device.link_status = "up" if operstate == "up" else "down"

            # Get speed
            speed = read_sysfs(os.path.join(device_path, "speed"))
            if speed and speed != "unknown":
                try:
                    speed_mbps = int(speed)
                    if speed_mbps > 0:
                        device.speed = f"{speed_mbps} Mbps"
                except ValueError:
                    pass

            # Get carrier info
            carrier = read_sysfs(os.path.join(device_path, "carrier"))
            if carrier == "1":
                device.duplex = read_sysfs(os.path.join(device_path, "duplex")) or ""

            # Get statistics
            rx_bytes = read_sysfs(os.path.join(device_path, "statistics/rx_bytes"))
            tx_bytes = read_sysfs(os.path.join(device_path, "statistics/tx_bytes"))
            rx_errors = read_sysfs(os.path.join(device_path, "statistics/rx_errors"))
            tx_errors = read_sysfs(os.path.join(device_path, "statistics/tx_errors"))

            if rx_bytes:
                device.rx_bytes = int(rx_bytes)
            if tx_bytes:
                device.tx_bytes = int(tx_bytes)
            if rx_errors:
                device.rx_errors = int(rx_errors)
            if tx_errors:
                device.tx_errors = int(tx_errors)

            # Get IP address using ip command
            device.ip_address = self._get_ip_address(entry)

            # Detect connection type
            device.connection_type = self._detect_connection_type(device)

            # Skip loopback
            if device.interface == "lo":
                continue

            devices.append(device)

        return devices

    def _get_device_type(self, device_path: str) -> str:
        """Determine network device type."""
        # Check if wireless
        wireless_path = os.path.join(device_path, "wireless")
        if os.path.exists(wireless_path):
            return "Wireless"

        # Check if bridge
        bridge_path = os.path.join(device_path, "bridge")
        if os.path.exists(bridge_path):
            return "Bridge"

        # Check if VLAN
        if device_path.endswith("."):
            return "VLAN"

        # Check if virtual (tun/tap)
        tun_path = f"/sys/class/net/{os.path.basename(device_path)}/tun_flags"
        if os.path.exists(tun_path):
            return "Tunnel"

        return "Ethernet"

    def _get_net_driver(self, device_path: str) -> str:
        """Get the network driver name."""
        driver_link = os.path.join(device_path, "device/driver")
        if os.path.exists(driver_link):
            try:
                return os.path.basename(os.readlink(driver_link))
            except OSError:
                pass
        return ""

    def _get_ip_address(self, interface: str) -> str:
        """Get IP address for an interface using ip command."""
        success, output = run_command(f"ip -4 addr show {interface} 2>/dev/null")
        if not success:
            return ""

        match = re.search(r'inet\s+(\d+\.\d+\.\d+\.\d+)', output)
        return match.group(1) if match else ""

    def _detect_connection_type(self, device: NetworkDevice) -> str:
        """Detect the physical connection type."""
        if device.type == "Wireless":
            return "Wi-Fi"
        elif device.type == "Bridge":
            return "Bridge"
        elif device.type == "Tunnel":
            return "Virtual"
        elif device.type == "VLAN":
            return "VLAN"

        # Check speed for Ethernet classification
        if device.speed:
            speed_match = re.search(r'(\d+)', device.speed)
            if speed_match:
                speed_val = int(speed_match.group(1))
                if speed_val >= 1000:
                    return "Gigabit Ethernet"
                elif speed_val >= 100:
                    return "Fast Ethernet"
                else:
                    return "Ethernet"

        return "Ethernet"

    def _detect_macos(self) -> list[NetworkDevice]:
        """Detect network devices on macOS."""
        devices = []
        success, output = run_command("ifconfig -a 2>/dev/null")

        if not success:
            return devices

        current_device = None

        for line in output.split('\n'):
            line = line.strip()

            # Match interface header
            match = re.match(r'^(\w+):', line)
            if match:
                if current_device and current_device.interface != "lo0":
                    devices.append(current_device)

                current_device = NetworkDevice()
                current_device.interface = match.group(1)
                current_device.link_status = "down"

                if "UP" in line:
                    current_device.link_status = "up"

                # Detect type
                if current_device.interface.startswith("en"):
                    current_device.type = "Ethernet"
                    current_device.connection_type = "Ethernet"
                elif current_device.interface.startswith("lo"):
                    current_device.type = "Loopback"
                else:
                    current_device.type = "Unknown"
                continue

            if not current_device:
                continue

            # Parse MAC address
            ether_match = re.search(r'ether\s+([0-9a-fA-F:]+)', line)
            if ether_match:
                current_device.mac_address = ether_match.group(1)

            # Parse IP address
            inet_match = re.search(r'inet\s+(\d+\.\d+\.\d+\.\d+)', line)
            if inet_match:
                current_device.ip_address = inet_match.group(1)

            # Parse MTU
            mtu_match = re.search(r'mtu\s+(\d+)', line)
            if mtu_match:
                current_device.mtu = int(mtu_match.group(1))

            # Parse media type for connection info
            media_match = re.search(r'media:\s+<(.+?)>', line)
            if media_match:
                media = media_match.group(1)
                if "autoselect" in media:
                    current_device.link_status = "up"

        if current_device and current_device.interface != "lo0":
            devices.append(current_device)

        return devices

    def _detect_windows(self) -> list[NetworkDevice]:
        """Detect network devices on Windows."""
        devices = []
        success, output = run_command(
            "powershell -Command \"Get-NetAdapter | Select-Object Name, InterfaceDescription, "
            "MacAddress, LinkSpeed, Status, MediaType, DriverDescription | "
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
                device = NetworkDevice()
                device.interface = item.get("Name", "")
                device.type = item.get("MediaType", "Ethernet")
                device.mac_address = item.get("MacAddress", "")
                device.speed = item.get("LinkSpeed", "")
                device.link_status = "up" if item.get("Status") == "Up" else "down"
                device.driver = item.get("DriverDescription", "")
                device.connection_type = "Ethernet"

                if "Wireless" in device.type or "Wi-Fi" in item.get("InterfaceDescription", ""):
                    device.type = "Wireless"
                    device.connection_type = "Wi-Fi"

                # Get IP address
                ip_success, ip_output = run_command(
                    f"powershell -Command \"(Get-NetIPAddress -InterfaceAlias '{device.interface}' "
                    f"-AddressFamily IPv4 -ErrorAction SilentlyContinue).IPAddress\" 2>/dev/null"
                )
                if ip_success and ip_output:
                    device.ip_address = ip_output.strip()

                devices.append(device)
        except (json.JSONDecodeError, KeyError):
            pass

        return devices

    def _analyze_health(self, device: NetworkDevice):
        """Analyze network device health."""
        score = 100
        issues = []

        # Check link status
        if device.link_status != "up":
            score -= 50
            issues.append("Interface is DOWN - no network connectivity")

        # Check for errors
        if device.rx_errors > 0:
            score -= 15
            issues.append(f"Receive errors detected: {device.rx_errors}")
        if device.tx_errors > 0:
            score -= 15
            issues.append(f"Transmit errors detected: {device.tx_errors}")

        # Check if no IP address
        if not device.ip_address and device.link_status == "up":
            score -= 20
            issues.append("No IPv4 address assigned")

        # Check speed
        if device.speed:
            speed_match = re.search(r'(\d+)', device.speed)
            if speed_match:
                speed_val = int(speed_match.group(1))
                if speed_val < 100:
                    score -= 10
                    issues.append(f"Low link speed: {device.speed}")

        # Check for virtual interfaces
        if device.type in ("Bridge", "VLAN", "Tunnel", "Virtual"):
            score -= 5
            issues.append("Virtual interface")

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
