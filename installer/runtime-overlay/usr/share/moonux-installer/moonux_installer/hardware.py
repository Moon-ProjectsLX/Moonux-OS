from pathlib import Path

GPU_VENDORS = {
    "0x10de": "NVIDIA",
    "0x1002": "AMD",
    "0x8086": "Intel",
}

def detect_gpus():
    devices = []
    root = Path("/sys/bus/pci/devices")

    if not root.exists():
        return devices

    for device in root.iterdir():
        try:
            if (device / "class").read_text().strip().startswith("0x03"):
                vendor_id = (device / "vendor").read_text().strip().lower()
                vendor = GPU_VENDORS.get(vendor_id, "Unknown")
                devices.append({
                    "vendor": vendor,
                    "vendor_id": vendor_id,
                    "device_id": (device / "device").read_text().strip(),
                    "pci_address": device.name,
                })
        except (OSError, ValueError):
            continue

    return devices
