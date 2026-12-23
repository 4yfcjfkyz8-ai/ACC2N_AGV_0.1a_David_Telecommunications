from communication.link_model import LinkModel

class WiFiLink(LinkModel):
    """Simulated 2.4 GHz Wi-Fi link for drive commands and camera/video control."""
    def __init__(self, seed=None):
        super().__init__("Wi-Fi 2.4 GHz", seed)

    def transmit(self, payload, distance_m=50):
        return super().transmit(payload, distance_m, max_range_m=100,
                                base_latency_ms=35, jitter_ms=12)

    def test(self, distance_m=100, duration_s=5, rate_hz=20):
        return super().test(distance_m, duration_s, rate_hz, 100, 35, 12,
                            latency_limit_ms=200)
