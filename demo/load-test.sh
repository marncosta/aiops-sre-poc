#!/bin/bash
hey -n 10000 -c 100 http://app-service:8080/  # simula spike
echo "Load test done - check Grafana for anomalies"
