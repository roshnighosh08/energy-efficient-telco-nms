import random
import time
from prometheus_client import Gauge, start_http_server

# Prometheus metrics modeling SNMP MIB telemetry for telco base stations
BS_POWER_WATTS = Gauge(
    "telco_base_station_power_watts",
    "Current power consumption of the base station in Watts",
    ["station_id"],
)
BS_TRAFFIC_MBPS = Gauge(
    "telco_base_station_traffic_mbps",
    "Current network traffic throughput in Mbps",
    ["station_id"],
)
BS_USERS = Gauge(
    "telco_base_station_active_users",
    "Number of connected subscribers on the base station",
    ["station_id"],
)
BS_STATE = Gauge(
    "telco_base_station_state",
    "Operational state predicted by ML scheduler (1=ACTIVE, 0=SLEEP)",
    ["station_id"],
)


def update_metrics():
    for i in range(1, 11):
        station_id = f"BS-{i:03d}"
        # Simulate mixed low/high load across stations
        traffic = round(random.uniform(40, 850), 2)
        users = int(traffic * random.uniform(0.15, 0.28))

        if traffic < 140 and users < 35:
            state = 0  # SLEEP
            power = 180.0
        else:
            state = 1  # ACTIVE
            power = round(800 + (traffic / 900.0) * 1200, 2)

        BS_TRAFFIC_MBPS.labels(station_id=station_id).set(traffic)
        BS_USERS.labels(station_id=station_id).set(users)
        BS_STATE.labels(station_id=station_id).set(state)
        BS_POWER_WATTS.labels(station_id=station_id).set(power)


if __name__ == "__main__":
    PORT = 8000
    start_http_server(PORT)
    print(f"Prometheus metrics exporter running at http://localhost:{PORT}/metrics")
    print("Press Ctrl+C to stop.")
    while True:
        update_metrics()
        time.sleep(5)