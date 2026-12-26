import time
import psutil
import statistics
import os
from pathlib import Path

from app import model as model_module

# Configuration

IMAGE_PATH = Path('agri_0_2863.jpeg')

WARMUP_RUN = 10
BENCHMARK_RUN = 50

CONF_THRESHOLD = 0.5

# Load image

if not IMAGE_PATH.exists():
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

image_bytes = IMAGE_PATH.read_bytes()

process = psutil.Process(os.getpid())

# Helper function

def calculate_stats(times):
    return {
        "min": min(times),
        "max": max(times),
        "mean": statistics.mean(times),
        "median": statistics.median(times),
        "p95": sorted(times)[int(len(times) * 0.95) -1]
    }

def print_stats(title, times):

    stats = calculate_stats(times)

    print(f"{title}\n")

    print(f"Minimum: {stats['min']}")
    print(f"Maximum: {stats['max']}")
    print(f"Mean   : {stats['mean']}")
    print(f"Median : {stats['median']}")
    print(f"p95    : {stats['p95']}")

# 1. Memory before Benchmark

memory_before = process.memory_info().rss / (1024.0 * 1024.0)

print("\n ===== Inference Benchmark ===== \n")

print(f"Image: {IMAGE_PATH}")
print(f"Image: {len(image_bytes) / 1024:.2f} KB")
print(f"Warmup runs: {WARMUP_RUN}")
print(f"Benchmark runs: {BENCHMARK_RUN}")

print(f"Initial RAM usage: {memory_before:.2f} MB")

# 2. Warmup

print("Running warmup")

for _ in range(WARMUP_RUN):
    model_module.predict_from_bytes(
        image_bytes,
        conf_threshold=CONF_THRESHOLD,
        annotate=True
    )

print("Warmup completed.")


# 3. Pure ONNX Inference Benchmark

print("\nBenchmarking pure ONNX inference...")

frame = model_module.load_image_from_bytes(image_bytes)

input_tensor, ratio, padding = model_module.preprocess_image(frame)

inference_times = []

for _ in range(BENCHMARK_RUN):
    start = time.perf_counter()

    model_module.model.run(
        [model_module.output_name],
        {model_module.input_name: input_tensor}
    )

    end = time.perf_counter()

    inference_times.append((end - start) * 1000)

print(f"Pure ONNS inference time: {inference_times}")


# 4. END-TO-END Prediction without annotation

print("\nBenchmarking prediction without annotation...")
prediction_times = []

for _ in range(BENCHMARK_RUN):

    start = time.perf_counter()

    detections, _ = model_module.predict_from_bytes(
        image_bytes,
        conf_threshold=CONF_THRESHOLD,
        annotate=False
    )

    end = time.perf_counter()

    prediction_times.append((end - start) * 1000)

print_stats("END-TO-END PREDICTION (NO ANNOTATION)", prediction_times)

    
# END-TO-END Prediction with annotation

print("\nBenchmarking with annotation...")

annotated_times = []

for _ in range(BENCHMARK_RUN):
    start = time.perf_counter()
    detection, annotation = model_module.predict_from_bytes(
        image_bytes,
        conf_threshold=CONF_THRESHOLD,
        annotate=True
    )

    end = time.perf_counter()

    annotated_times.append((end - start) *1000)

print(f"END-TO-END Prediction (with annotation): {annotated_times}")

# Memory after bechmark

memory_after = process.memory_info().rss / (1024 *1024)

print("==== Memory Usage ====")

print(f"RAM before benchmark: {memory_before:.2f} MB")
print(f"RAM before benchmark: {memory_after:.2f} MB")
print(f"RAM difference: {memory_after - memory_before:.2f} MB")

print("==== Benchmark Completed ====")