# Energy-Efficient Telco Network Management

## Overview
Telecom operators face high operational expenditure (OPEX) because base stations consume significant power even during low-traffic hours. This project implements a lightweight Network Management System (NMS) prototype that monitors SNMP-style base station power and traffic metrics, exposes them in **Prometheus** format, and uses a **Scikit-learn** Random Forest classifier to optimize `ACTIVE`/`SLEEP` scheduling.

## Architecture
```text
+-----------------------+     +------------------------+     +---------------------------+
|   simulator.py        | --> |  energy_optimizer.py   | --> | energy_savings_chart.png  |
| (SNMP-style Telemetry)|     | (Scikit-learn RF Model)|     | (Power & OPEX Savings)    |
+-----------------------+     +------------------------+     +---------------------------+
            |
            v
+-----------------------+     +------------------------+
|  metrics_exporter.py  | --> |  Prometheus / Grafana  |
| (HTTP :8000/metrics)  |     |  (Live Observability)  |
+-----------------------+     +------------------------+
