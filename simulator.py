import numpy as np
import pandas as pd


def simulate_base_station_data(num_stations: int = 10, days: int = 30, seed: int = 42) -> pd.DataFrame:
    """
    Simulates hourly SNMP-style telecom base station metrics:
    - active_users: connected mobile subscribers
    - traffic_mbps: downlink/uplink throughput
    - cpu_utilization_pct: baseband unit CPU usage
    - baseline_power_watts: power consumed when always ACTIVE
    - optimal_state: 1 = ACTIVE, 0 = SLEEP (eligible for low-power mode)
    """
    rng = np.random.default_rng(seed)
    records = []

    for station_idx in range(1, num_stations + 1):
        station_id = f"BS-{station_idx:03d}"
        station_profile = rng.uniform(0.75, 1.35)  # urban vs. suburban load factor

        for day in range(days):
            for hour in range(24):
                # Realistic daily traffic curve: low from 1 AM - 5 AM, peaks at 10 AM - 9 PM
                if 1 <= hour <= 5:
                    load_factor = rng.uniform(0.03, 0.14)
                elif 6 <= hour <= 8 or 22 <= hour <= 23:
                    load_factor = rng.uniform(0.20, 0.45)
                else:
                    load_factor = rng.uniform(0.55, 0.98)

                load_factor = np.clip(load_factor * station_profile, 0.02, 1.0)
                active_users = int(load_factor * rng.integers(180, 260))
                traffic_mbps = round(load_factor * rng.uniform(350, 950), 2)
                cpu_utilization = round(np.clip(load_factor * 92 + rng.normal(0, 4), 5, 99), 2)

                # Typical macro base station draws ~800W idle + up to ~1,200W under load
                baseline_power_watts = round(800 + (load_factor * 1200) + rng.normal(0, 25), 2)

                # Sleep mode eligibility rule (low traffic, few users, low CPU)
                optimal_state = 0 if (traffic_mbps < 140 and active_users < 35 and cpu_utilization < 25) else 1

                # Simulated power if placed into SLEEP (~180W standby)
                sleep_power_watts = 180.0

                records.append({
                    "station_id": station_id,
                    "day": day + 1,
                    "hour": hour,
                    "active_users": active_users,
                    "traffic_mbps": traffic_mbps,
                    "cpu_utilization_pct": cpu_utilization,
                    "baseline_power_watts": baseline_power_watts,
                    "sleep_power_watts": sleep_power_watts,
                    "optimal_state": optimal_state,
                })

    return pd.DataFrame(records)


if __name__ == "__main__":
    df = simulate_base_station_data()
    output_file = "base_station_metrics.csv"
    df.to_csv(output_file, index=False)
    print(f"Generated {len(df)} telemetry records for 10 base stations -> {output_file}")
    print(df.head(6).to_string(index=False))