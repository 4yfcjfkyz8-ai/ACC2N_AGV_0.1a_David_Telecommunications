from communication.link_model import LinkModel

class LoRaLink(LinkModel):
    """Simulated long-range LoRa telemetry link; not intended for video or driving."""
    def __init__(self, seed=None):
        super().__init__("LoRa", seed)

    def transmit(self, payload, distance_m=500):
        return super().transmit(payload, distance_m, max_range_m=1000,
                                base_latency_ms=95, jitter_ms=25)

    def test(self, distance_m=1000, duration_s=5, rate_hz=5):
        return super().test(distance_m, duration_s, rate_hz, 1000, 95, 25)
