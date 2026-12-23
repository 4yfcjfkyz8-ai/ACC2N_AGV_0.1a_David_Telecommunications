import random
class LinkModel:
    """Simulated wireless communication performance model."""
    def __init__(self, name, seed=None):
        self.name = name
        self.rng = random.Random(seed)
    def transmit(
        self,
        payload,
        distance_m,
        max_range_m,
        base_latency_ms,
        jitter_ms
    ):
        distance_m = max(0.0, float(distance_m))
        load = distance_m / max_range_m
        # Low packet loss within the designed communication range.
        if load <= 1.0:
            loss_probability = 0.002 + 0.008 * (load ** 4)
        # Rapidly increasing packet loss beyond designed range.
        else:
            loss_probability = min(
                0.98,
                0.01 + 0.94 * ((load - 1.0) / 0.3) ** 1.5
            )
        delivered = self.rng.random() >= loss_probability
        latency = max(
            1.0,
            self.rng.gauss(
                base_latency_ms + load * 35,
                jitter_ms
            )
        )
        return {
            "delivered": delivered,
            "latency_ms": round(latency, 2),
            "distance_m": distance_m,
            "payload": payload if delivered else None,
            "loss_probability": round(loss_probability, 4)
        }
    def test(
        self,
        distance_m,
        duration_s,
        rate_hz,
        max_range_m,
        base_latency_ms,
        jitter_ms,
        latency_limit_ms=None
    ):
        sent = max(1, int(duration_s * rate_hz))
        received = 0
        latencies = []
        for _ in range(sent):
            result = LinkModel.transmit(
                self,
                {"test": True},
                distance_m,
                max_range_m,
                base_latency_ms,
                jitter_ms
            )
            if result["delivered"]:
                received += 1
                latencies.append(result["latency_ms"])
        lost = sent - received
        packet_delivery_ratio = (received / sent) * 100
        packet_loss_ratio = (lost / sent) * 100
        average_latency = (
            sum(latencies) / len(latencies)
            if latencies else float("inf")
        )
        passed = (
            distance_m <= max_range_m
            and packet_delivery_ratio >= 95.0
        )
        if latency_limit_ms is not None:
            passed = passed and average_latency <= latency_limit_ms
        return {
            "sent": sent,
            "received": received,
            "lost": lost,
            "PDR": round(packet_delivery_ratio, 2),
            "loss_percent": round(packet_loss_ratio, 2),
            "avg_latency_ms": round(average_latency, 2),
            "pass": passed
        }