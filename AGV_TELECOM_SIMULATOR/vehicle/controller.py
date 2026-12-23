class VehicleController:
    def __init__(self):
        self.throttle = 0.0
        self.steering = 0.0
        self.mode = "MANUAL"

    @staticmethod
    def _clamp(value):
        return max(-1.0, min(1.0, float(value)))

    def command(self, throttle, steering):
        self.throttle = self._clamp(throttle)
        self.steering = self._clamp(steering)
        return {
            "type": "drive_command",
            "throttle": self.throttle,
            "steering": self.steering,
            "mode": self.mode,
        }

    def stop(self):
        self.throttle = self.steering = 0.0
        return self.command(0, 0)
