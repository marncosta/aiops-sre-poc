import json
from kafka import KafkaConsumer, KafkaProducer
from sklearn.cluster import KMeans
import numpy as np
import pandas as pd
from prophet import Prophet
import requests
import sys

# Kafka setup
consumer = KafkaConsumer("alerts-raw", bootstrap_servers=["kafka:9092"])
producer = KafkaProducer(bootstrap_servers=["kafka:9092"])

alerts_batch = []
for msg in consumer:
    alert = json.loads(msg.value)
    alerts_batch.append([alert["cpu"], alert["latency"], alert["time"]])

    if len(alerts_batch) >= 5:
        # Anomaly detection (simplified z-score)
        df = pd.DataFrame(alerts_batch, columns=["cpu", "latency", "time"])
        df["cpu_z"] = (df["cpu"] - df["cpu"].mean()) / df["cpu"].std()
        anomaly_score = (np.abs(df["cpu_z"]) > 2).mean()

        # Clustering
        kmeans = KMeans(n_clusters=2).fit(df[["cpu", "latency"]])
        cluster_size = max(np.bincount(kmeans.labels_))

        if anomaly_score > 0.8 and cluster_size > 3:
            incident = {
                "incident_id": f"inc-{int(time.time())}",
                "anomaly_score": float(anomaly_score),
                "cluster_size": cluster_size,
                "rca": "CPU+Latency anomaly cluster",
                "alerts": len(alerts_batch)
            }
            producer.send("aiops-incidents", json.dumps(incident).encode())

            # PagerDuty trigger
            pd_payload = {
                "routing_key": "YOUR_PD_KEY",
                "event_action": "trigger",
                "payload": {"summary": incident["rca"]}
            }
            requests.post("https://events.pagerduty.com/v2/enqueue", json=pd_payload)

        alerts_batch = []
