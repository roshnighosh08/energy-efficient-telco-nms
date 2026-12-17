import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

COST_PER_KWH_USD = 0.14  # Average commercial electricity tariff


def main():
    df = pd.read_csv("base_station_metrics.csv")

    features = ["hour", "active_users", "traffic_mbps", "cpu_utilization_pct"]
    X = df[features]
    y = df["optimal_state"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    print("=== AI Base Station Scheduler Results ===")
    print(f"Model Accuracy: {acc * 100:.2f}%\n")
    print(classification_report(y_test, y_pred, target_names=["SLEEP", "ACTIVE"]))

    # Apply predictions to full dataset to compute energy savings
    df["predicted_state"] = model.predict(X)
    df["optimized_power_watts"] = df.apply(
        lambda row: row["baseline_power_watts"] if row["predicted_state"] == 1 else row["sleep_power_watts"],
        axis=1,
    )

    baseline_kwh = df["baseline_power_watts"].sum() / 1000.0
    optimized_kwh = df["optimized_power_watts"].sum() / 1000.0
    saved_kwh = baseline_kwh - optimized_kwh
    saved_pct = (saved_kwh / baseline_kwh) * 100.0
    saved_cost = saved_kwh * COST_PER_KWH_USD

    print("=== Energy & OPEX Savings (30 Days, 10 Base Stations) ===")
    print(f"Baseline Energy Consumption : {baseline_kwh:,.2f} kWh")
    print(f"AI-Optimized Consumption    : {optimized_kwh:,.2f} kWh")
    print(f"Total Energy Saved          : {saved_kwh:,.2f} kWh ({saved_pct:.2f}%)")
    print(f"Estimated OPEX Saved        : ${saved_cost:,.2f} / month")

    # Save hourly comparison chart
    hourly = df.groupby("hour")[["baseline_power_watts", "optimized_power_watts"]].mean()

    plt.figure(figsize=(10, 5))
    plt.plot(hourly.index, hourly["baseline_power_watts"], label="Baseline (Always ACTIVE)", linewidth=2.5, color="#e74c3c", marker="o")
    plt.plot(hourly.index, hourly["optimized_power_watts"], label="AI-Optimized (Dynamic SLEEP/ACTIVE)", linewidth=2.5, color="#2ecc71", marker="s")
    plt.fill_between(
        hourly.index,
        hourly["optimized_power_watts"],
        hourly["baseline_power_watts"],
        color="#2ecc71",
        alpha=0.18,
        label=f"Energy Saved ({saved_pct:.1f}%)",
    )
    plt.title("Average Hourly Power Consumption per Telco Base Station", fontsize=13, fontweight="bold")
    plt.xlabel("Hour of Day (0–23)")
    plt.ylabel("Average Power (Watts)")
    plt.xticks(range(0, 24))
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig("energy_savings_chart.png", dpi=150)
    print("\nSaved chart -> energy_savings_chart.png")


if __name__ == "__main__":
    main()