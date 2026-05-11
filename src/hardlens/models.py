"""
Hardware device data models.
Defines structured representations for all supported device types.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class DeviceCategory(Enum):
    """Hardware device categories."""
    USB = "usb"
    PCI = "pci"
    STORAGE = "storage"
    NETWORK = "network"
    DISPLAY = "display"
    BLUETOOTH = "bluetooth"
    AUDIO = "audio"


class HealthStatus(Enum):
    """Device health status levels."""
    EXCELLENT = "excellent"
    GOOD = "good"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class ConnectionType(Enum):
    """Device connection types."""
    USB_A = "USB-A"
    USB_C = "USB-C"
    THUNDERBOLT = "Thunderbolt"
    MICRO_USB = "Micro-USB"
    MINI_USB = "Mini-USB"
    LIGHTNING = "Lightning"
    HDMI = "HDMI"
    DISPLAYPORT = "DisplayPort"
    ETHERNET = "Ethernet"
    WIFI = "Wi-Fi"
    BLUETOOTH = "Bluetooth"
    SATA = "SATA"
    NVME = "NVMe"
    M2 = "M.2"
    PCIE = "PCIe"
    INTERNAL = "Internal"
    UNKNOWN = "Unknown"


@dataclass
class USBDevice:
    """USB device information."""
    bus: int = 0
    device: int = 0
    vendor_id: str = ""
    product_id: str = ""
    vendor_name: str = ""
    product_name: str = ""
    serial: str = ""
    device_class: str = ""
    subclass: str = ""
    protocol: str = ""
    speed: str = ""
    max_power: str = ""
    connection_type: str = ""
    driver: str = ""
    device_path: str = ""
    capabilities: list = field(default_factory=list)
    health_score: int = 0
    health_status: str = "unknown"
    issues: list = field(default_factory=list)
    raw_info: dict = field(default_factory=dict)


@dataclass
class PCIDevice:
    """PCI device information."""
    bus: str = ""
    slot: str = ""
    vendor_id: str = ""
    device_id: str = ""
    vendor_name: str = ""
    device_name: str = ""
    class_name: str = ""
    subclass_name: str = ""
    driver: str = ""
    subsystem_vendor: str = ""
    subsystem_device: str = ""
    irq: str = ""
    memory_ranges: list = field(default_factory=list)
    capabilities: list = field(default_factory=list)
    health_score: int = 0
    health_status: str = "unknown"
    issues: list = field(default_factory=list)
    raw_info: dict = field(default_factory=dict)


@dataclass
class StorageDevice:
    """Storage device information."""
    name: str = ""
    model: str = ""
    vendor: str = ""
    serial: str = ""
    size: int = 0
    interface: str = ""
    connection_type: str = ""
    rotational: bool = False
    read_only: bool = False
    removable: bool = False
    filesystem: str = ""
    mount_point: str = ""
    read_speed: float = 0.0
    write_speed: float = 0.0
    temperature: Optional[int] = None
    health_score: int = 0
    health_status: str = "unknown"
    issues: list = field(default_factory=list)
    smart_data: dict = field(default_factory=dict)
    raw_info: dict = field(default_factory=dict)


@dataclass
class NetworkDevice:
    """Network device information."""
    interface: str = ""
    type: str = ""
    mac_address: str = ""
    ip_address: str = ""
    ipv6_address: str = ""
    gateway: str = ""
    dns_servers: list = field(default_factory=list)
    speed: str = ""
    link_status: str = ""
    duplex: str = ""
    mtu: int = 0
    driver: str = ""
    connection_type: str = ""
    ssid: str = ""
    signal_strength: int = 0
    rx_bytes: int = 0
    tx_bytes: int = 0
    rx_errors: int = 0
    tx_errors: int = 0
    health_score: int = 0
    health_status: str = "unknown"
    issues: list = field(default_factory=list)
    raw_info: dict = field(default_factory=dict)


@dataclass
class DisplayDevice:
    """Display device information."""
    name: str = ""
    vendor: str = ""
    model: str = ""
    serial: str = ""
    resolution: str = ""
    refresh_rate: str = ""
    color_depth: str = ""
    connection_type: str = ""
    dpi: int = 0
    physical_width: int = 0
    physical_height: int = 0
    primary: bool = False
    enabled: bool = True
    hdr_support: bool = False
    color_space: str = ""
    health_score: int = 0
    health_status: str = "unknown"
    issues: list = field(default_factory=list)
    raw_info: dict = field(default_factory=dict)


@dataclass
class DiagnosticReport:
    """Complete hardware diagnostic report."""
    timestamp: str = ""
    hostname: str = ""
    os_info: dict = field(default_factory=dict)
    usb_devices: list = field(default_factory=list)
    pci_devices: list = field(default_factory=list)
    storage_devices: list = field(default_factory=list)
    network_devices: list = field(default_factory=list)
    display_devices: list = field(default_factory=list)
    overall_health_score: int = 0
    overall_health_status: str = "unknown"
    summary: str = ""
    warnings: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
