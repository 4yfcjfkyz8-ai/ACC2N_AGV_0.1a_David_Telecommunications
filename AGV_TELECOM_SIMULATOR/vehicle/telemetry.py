from datetime import datetime, timezone
import random

def make_telemetry(vehicle, camera):
    """Create the required JSON-compatible LoRa telemetry packet."""
    return {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "x": round(random.uniform(0, 100), 2),
        "y": round(random.uniform(0, 100), 2),
        "heading": round(random.uniform(0, 360), 1),
        "speed": round(abs(vehicle.throttle) * 2.0, 2),
        "battery_V": round(random.uniform(11.5, 12.6), 2),
        "tilt": camera.tilt_deg,
        "payload_kg": 0.0,
        "mode": vehicle.mode,
        "camera_pan_deg": camera.pan_deg,
    }
