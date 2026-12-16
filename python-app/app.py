import os
import sys
import math
import time
import signal
import socket
import logging
from concurrent.futures import ThreadPoolExecutor

import requests
from flask import Flask, jsonify, request

VERSION = "2.0"
MAX_COMPUTE_SECONDS = 15
HOSTNAME = socket.gethostname()  # Kubernetesben a Pod neve

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("app")

app = Flask(__name__)


# ---------- SERVER mód ----------

@app.route("/api/message")
def message():
    return jsonify(message="Hello from Python v2.0!", application="Kubernetes homework")


@app.route("/api/info")
def info():
    return jsonify(hostname=HOSTNAME, version=VERSION)


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


@app.route("/api/compute")
def compute():
    try:
        seconds = float(request.args.get("seconds", 5))
    except ValueError:
        return jsonify(error="seconds must be a number"), 400
    if not math.isfinite(seconds):
        return jsonify(error="seconds must be a finite number"), 400
    seconds = max(0.0, min(seconds, MAX_COMPUTE_SECONDS))

    start = time.perf_counter()
    deadline = start + seconds
    count, n = 0, 2
    while time.perf_counter() < deadline:
        if is_prime(n):
            count += 1
        n += 1

    return jsonify(
        hostname=HOSTNAME,
        execution_time=round(time.perf_counter() - start, 2),
        calculation="prime numbers",
        result=count,
    )


@app.route("/health")
def health():
    return jsonify(status="ok"), 200


# ---------- LOAD-GENERATOR mód ----------

def send_request(idx, url, seconds):
    start = time.perf_counter()
    try:
        r = requests.get(url, params={"seconds": seconds}, timeout=seconds + 15)
        took = time.perf_counter() - start
        backend = r.json().get("hostname", "?")
        log.info("request=%d status=%d backend=%s took=%.2fs", idx, r.status_code, backend, took)
    except (requests.RequestException, ValueError) as e:
        log.error("request=%d FAILED: %s", idx, e)


def run_load_generator():
    try:
        backend_url = os.environ["BACKEND_URL"].rstrip("/")
    except KeyError:
        log.error("BACKEND_URL environment variable is required")
        sys.exit(1)
    interval = float(os.environ.get("REQUEST_INTERVAL", "1"))
    duration = float(os.environ.get("COMPUTE_DURATION", "5"))
    concurrency = int(os.environ.get("CONCURRENT_REQUESTS", "3"))

    url = f"{backend_url}/api/compute"
    log.info("Load generator started: url=%s interval=%ss duration=%ss concurrency=%d",
             url, interval, duration, concurrency)

    batch = 0
    while True:
        batch += 1
        log.info("batch %d: sending %d requests", batch, concurrency)
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            for i in range(concurrency):
                pool.submit(send_request, i, url, duration)
        # a with-blokk végén megvárjuk a batch összes kérését
        time.sleep(interval)


# ---------- belépési pont ----------

if __name__ == "__main__":
    # PID 1-ként a Python alapból nem reagál SIGTERM-re -> 30 s-es leállási késés lenne
    signal.signal(signal.SIGTERM, lambda *_: os._exit(0))

    mode = os.environ.get("APP_MODE", "server").lower()
    if mode == "server":
        app.run(host="0.0.0.0", port=5000, threaded=True)
    elif mode == "load-generator":
        run_load_generator()
    else:
        log.error("Unknown APP_MODE: %s (use 'server' or 'load-generator')", mode)
        sys.exit(1)