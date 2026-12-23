class CameraGimbal:
    """Brochure-level gimbal model: 12 V, 360-degree pan, -30 to +60 tilt."""
    def __init__(self, voltage=12.0):
        self.voltage = voltage
        self.pan_deg = 0.0
        self.tilt_deg = 0.0
        self.video_enabled = True

    def aim(self, pan_deg, tilt_deg):
        self.pan_deg = float(pan_deg) % 360.0
        self.tilt_deg = max(-30.0, min(60.0, float(tilt_deg)))
        return {"pan_deg": round(self.pan_deg, 1),
                "tilt_deg": round(self.tilt_deg, 1),
                "video_enabled": self.video_enabled}
