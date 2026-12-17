from flask import Flask
from prometheus_client import Counter, Histogram, generate_latest
import time, random

app = Flask(__name__)
REQUESTS = Counter("app_requests_total", "Total requests", ["endpoint", "status"])
LATENCY = Histogram("app_request_seconds", "Request latency", ["endpoint"])

@app.route("/")
def home():
    with LATENCY.labels("/").time():
        time.sleep(random.uniform(0.05, 0.3))
    REQUESTS.labels("/", "200").inc()
    return "Hello from monitored app"

@app.route("/error")
def error():
    REQUESTS.labels("/error", "500").inc()
    return "Simulated error", 500

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": "text/plain"}

app.run(host="0.0.0.0", port=8000)
