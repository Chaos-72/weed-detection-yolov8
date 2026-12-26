
import gc
import time
import statistics
from pathlib import Path

import onnxruntime as ort


MODEL_PATH = Path(__file__).resolve().parent / "models" / "yolov8s_weed.onnx"
BENCHMARK_RUNS = 10


def benchmark_model_loading():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    startup_times = []

    print("\n===== ONNX Model Startup Benchmark =====")
    print(f"Model: {MODEL_PATH}")
    print(f"Benchmark runs: {BENCHMARK_RUNS}")

    for run in range(BENCHMARK_RUNS):
        gc.collect()

        start = time.perf_counter()

        session = ort.InferenceSession(
            str(MODEL_PATH),
            providers=["CPUExecutionProvider"]
        )

        end = time.perf_counter()

        startup_time = (end - start) * 1000
        startup_times.append(startup_time)

        print(f"Run {run + 1}: {startup_time:.2f} ms")

        del session
        gc.collect()

    warm_runs = startup_times[1:]

    print("\n===== Startup Statistics =====")
    print(f"Minimum : {min(startup_times):.2f} ms")
    print(f"Maximum : {max(startup_times):.2f} ms")
    print(f"Mean    : {statistics.mean(startup_times):.2f} ms")
    print(f"Median  : {statistics.median(startup_times):.2f} ms")

    print("\n===== Warm Session Statistics (Runs 2-10) =====")
    print(f"Mean    : {statistics.mean(warm_runs):.2f} ms")
    print(f"Median  : {statistics.median(warm_runs):.2f} ms")

    print("\nBenchmark completed.")


if __name__ == "__main__":
    benchmark_model_loading()
