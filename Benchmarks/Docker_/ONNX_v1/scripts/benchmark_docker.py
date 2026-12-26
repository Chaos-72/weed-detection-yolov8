import time
import statistics
import requests
import math
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8001"

HEALTH_URL = f"{BASE_URL}/health"
DETECT_URL = f"{BASE_URL}/detect-image"

CONFIDENCE_THRESHOLD = 0.5

IMAGE_PATH = Path(__file__).resolve().parent / "agri_0_2863.jpeg"


IMAGE_PATH = Path("E:/ML_DL_Projects/Weeds Detection/agri_0_2863.jpeg")

print("== Image path:", IMAGE_PATH)

HEALTH_WARMUP = 5
HEALTH_RUNS = 50

DETECT_WARMUP = 5
DETECT_RUNS =  50

TIMEOUT = 20


# Helper function

def calculate_stats(times):
    sorted_times = sorted(times)

    return {
        "min": min(times),
        "max": max(times),
        "mean": statistics.mean(times),
        "median": statistics.median(times),
        "p95": sorted_times[math.ceil(len(times) * 0.95) - 1],
    }


def benchmark_health(session):
    print("==== Health endpoint rechark =====")
    print(f"Warmup request: {HEALTH_WARMUP}")
    print(f"Benchmark request: {HEALTH_RUNS}")

    for _ in range(HEALTH_WARMUP):
        response = session.get(HEALTH_URL, timeout=TIMEOUT)

        response.raise_for_status()

    times = []

    for run in range(HEALTH_RUNS):
        start = time.perf_counter()

        response = session.get(HEALTH_URL, timeout=TIMEOUT)

        end = time.perf_counter()

        response.raise_for_status()

        times.append((end - start) * 1000)

        print(f"Request {run + 1}: {times[-1]:.2f} ms")

    print("\n ===== Health Statistics ======")
    stats = calculate_stats(times)
    
    for metric, value in stats.items():
        print(f"{metric.capitalize():<8}: {value:.2f} ms")


def benchmark_detection(session):
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(
            f"Test image not found: {IMAGE_PATH}"
            "Update IMAGE_PATH in benchmark_api.py"
        )

    image_bytes = IMAGE_PATH.read_bytes()

    print("\n ===== DETECTION ENDPOINT BENCHMARK")
    print(f"Image: {IMAGE_PATH.name}")
    print(f"Image size: {len(image_bytes) / 1024.0} KB")
    print(f"Cofidence threhold: {CONFIDENCE_THRESHOLD}")
    print(f"Warmup requests: {DETECT_WARMUP}")
    print(f"Benchamark requests: {DETECT_RUNS}")

    files = {
        "file" : (
            IMAGE_PATH.name,
            image_bytes,
            "image/jpeg"
        )
    }

    data = {
        "threshold" : str(CONFIDENCE_THRESHOLD)
    }

    for _ in range(DETECT_WARMUP):
        response = session.post(
            DETECT_URL,
            files=files,
            data=data,
            timeout=TIMEOUT
        )
        response.raise_for_status()


    times = []

    for run in range(DETECT_RUNS):
        start = time.perf_counter()

        response = session.post(
            DETECT_URL,
            files=files,
            data=data,
            timeout=TIMEOUT
        )

        end = time.perf_counter()

        response.raise_for_status()

        elapsed = (end - start) *1000
        times.append(elapsed)

        result = response.json()

        if "detections" not in result:
            raise ValueError("Unexpected API response: detections missing")

        print(
            f"Request {run + 1}: {elapsed:.2f} ms | "
            f"Detections: {len(result['detections'])}"
        )

    print("\n ===== DETECTION STATISTICS ======")
    stats = calculate_stats(times)

    for metric, value in stats.items():
        print(f"{metric.capitalize():<8}: {value:.2f} ms")

    print(f"\n Response size: {len(response.content) /1024:.2f} KB")
    print(f"Final detection count: {len(result['detections'])}")



def main():
    print("\n ====== HTTP API LATENCY BENCHMARK =====")

    with requests.Session() as session:
        # Verify API Availability before benchmarking
        response = session.get(HEALTH_URL, timeout=TIMEOUT)
        response.raise_for_status()

        print("Backend connection sucessful.")

        benchmark_health(session)
        benchmark_detection(session)


    print("\n ===== Benchmark Completed ======")

if __name__ == "__main__":
    main()