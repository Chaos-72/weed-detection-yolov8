import json
from pathlib import Path 

from app.model import predict_from_bytes

IMAGE_PATH = Path('agri_0_2863.jpeg')

CONFIDENCE = 0.5

image_bytes = IMAGE_PATH.read_bytes()

detections, annotated_image = predict_from_bytes(
    image_bytes,
    conf_threshold=CONFIDENCE,
    annotate=True
)

print("===== Baseline Results =====")

print("Confidence threshold =", CONFIDENCE)

print(json.dumps(detections, indent=4))

print("\nTotal detections: ", len(detections))

print("Annotated Image Generated", annotated_image is not None)

