# K8s-Monitoring with Prometheus and Grafana

A small Flask app that exposes custom Prometheus metrics, deployed on Kubernetes (minikube) and monitored with Prometheus and Grafana using the `kube-prometheus-stack` Helm chart.

## Architecture

Flask app (`/metrics`) -> Service -> ServiceMonitor -> Prometheus -> Grafana

## Tech stack

Python (Flask, prometheus_client), Docker, Kubernetes (minikube), Helm, Prometheus, Grafana

## Metrics exposed

| Metric | Type | Description |
|---|---|---|
| `app_requests_total` | Counter | Requests by endpoint and status |
| `app_request_seconds` | Histogram | Request latency by endpoint |

## Project structure 

```
app/         Flask app and Dockerfile
k8s/         Deployment, Service and ServiceMonitor manifests
monitoring/  Helm values and exported Grafana dashboard
load-test/   Traffic generation
docs/        Screenshots
```

## How to run

1. Start the cluster and install the monitoring stack:
```
minikube start --cpus=2 --memory=4096
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
```
2. Build the image and load it into  minikube:
```
docker build -t metrics-app:v1 ./app
minikube image load metrics-app:v1
```
3. Deploy the app: 
```
kubectl apply -f k8s/
```
4. Generate traffic:
```
kubectl apply -f load-test/load-generator.yaml
```
5. Open Grafana and import `monitoring/dashboards/metrics-app-overview.json`:
```
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80
```
Open `http://localhost:3000` and login with user `admin`. Get the password with:
```
kubectl get secret -n monitoring monitoring-grafana -o jsonpath="{.data.admin-password}" | base64 -d
```
Then go to Dashboards -> New -> Import and upload the JSON file.

## Dashboard

![Grafana dashboard](docs/grafana-dashboard.png)

Panels: request rate, error rate (%), p95 latency.

## What I learned

- How a ServiceMonitor discovers targets, and why its labels must match the Helm release.
- Writing PromQL for rates, error ratios and latency percentiles.
- Debugging scrape targets in Prometheus.

## Next steps 

- Alert rules for high error rate and pod crashes
- Alertmanager notifications (Slack or email)
- CI pipeline to build and deploy automatically