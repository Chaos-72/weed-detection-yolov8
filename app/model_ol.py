from pathlib import Path
import os
import base64
import logging

import numpy as np
import cv2
from ultralytics import YOLO

logger = logging.getLogger("app.model")
# logger.setLevel(logging.DEBUG)
# handler = logging.StreamHandler()
# handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s"))
# logger.addHandler(handler)


# Resolve the repository root from this file and then model path

REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(REPO_ROOT / "models/yolov8s_weed.onnx")))


# A fixed color palette for drawing bounding boxes.
bbox_colors = [
    (164, 120, 87),
    (68, 148, 228),
    (93, 97, 209),
    (178, 182, 133),
    (88, 159, 106),
    (96, 202, 231),
    (159, 124, 168),
    (169, 162, 241),
    (98, 118, 150),
    (172, 176, 184),
]

# Try to load model at import time. If loading fails, we keep model=None and let callers handle

model = None
labels = {}
_model_load_error = None

try:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
    logger.info(f"Loading YOLO model from: {MODEL_PATH}")
    model = YOLO(str(MODEL_PATH), task='detect')
    labels = getattr(model, "names", {}) or {}
    logger.info(f"Model loaded - {len(labels)} labels available")

except Exception as e:
    _model_load_error = e
    logger.exception("Failed to load model at startup.")


def load_image_from_bytes(image_bytes: bytes) -> np.ndarray:
    """
    Decode uploaded image bytes into a BGR OpenCV image.
    Raises ValueError on decode failure.
    """
    if not image_bytes:
        raise ValueError("Empty image bytes provided")

    image_array = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if frame is None:
        raise ValueError("Unable to decode image bytes. Make sure the upload is a valid image file.")
    return frame

def draw_detections(frame: np.ndarray, detection_items: list[dict]) -> np.ndarray:
    """Draw bounding boxes, labels and confidence on the image"""
    annotated = frame.copy()

    for item in detection_items:
        # print(item)
        xmin, ymin, xmax, ymax = item['bbox']
        class_idx = item['class_id']
        label = item['class_name']
        confidence = item['confidence']
        color = bbox_colors[class_idx% len(bbox_colors)]

        # Draw rectangle and text label
        cv2.rectangle(annotated, (xmin, ymin), (xmax, ymax), color, thickness=2)

        label_text = f"{label}: {confidence: .2f}"
        text_size, baseline = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1 )
        label_ymin = max(ymin, text_size[1] + 10)

        cv2.rectangle(
            annotated,
            (xmin, label_ymin - text_size[1] - 10),
            (xmin + text_size[0], label_ymin + baseline - 10),
            color,
            thickness = cv2.FILLED,
        ) 

        cv2.putText(
            annotated,
            label_text,
            (xmin, label_ymin - 7),
            cv2.FONT_HERSHEY_SIMPLEX, 
            0.5,
            (0, 0, 0),
            thickness= 1,
        )

    return annotated

def encode_image_to_base64(image: np.ndarray) -> str:
    """
    Encode an OpenCV image to JPEG bytes and then return a base64 string. 
    Raises RuntimeError if encoding fails.
    """
    success, encoded_image = cv2.imencode(".jpg", image)

    if not success:
        raise RuntimeError("Failed to encode annotated image to JPEG")
    return base64.b64encode(encoded_image.tobytes()).decode("utf-8")


def predict_from_bytes(
    image_bytes: bytes,
    conf_threshold: float = 0.5,
    annotate: bool = True,
) -> tuple[list[dict], str | None]:
    """
    Run model inference on raw image bytes.

    Returns:
        (detection_items, annotated_image_base64)

    detection_items: list of dicts with keys: bbox [xmin,ymin,xmax,ymax], class_id, class_name, confidence
    annotated_image_base64: base64-encoded JPEG bytes of the annotated image (or None if annotate=False)

    Raises:
        ValueError for bad input (e.g. invalid image bytes)
        RuntimeError for model-related or encoding errors
    """

    if _model_load_error is not None:
        # Model failed to load at import time; surface that clearly.
        logger.error("Model was not loaded successfully at startup.")
        raise RuntimeError(f"Model load error: {_model_load_error}")

    if model is None:
        raise RuntimeError("Model is not available.")

    try:
        frame = load_image_from_bytes(image_bytes)
    except:
        logger.exception("Image decoding failed.")
        raise


    try:
        # Run inference. model(...) returns an Ultralytics Results object.
        results = model(frame, verbose=False)
        if results is None or len(results) == 0:
            # Unexpected but handle gracefully: return empty detections and optionally annotated original image.
            logger.warning("Model returned no results object; returning empty detection list.")
            detection_items = []
            annotated_b64 = None
            if annotate:
                annotated_b64 = encode_image_to_base64(frame)
            return detection_items, annotated_b64

        detections = results[0].boxes # Ultralytics results: results[0].boxes
        detection_items: list[dict] = []

        # iterate detections; handle empty gracefully
        if detections is None:
            logger.debug("results[0].boxes is None - no boxes detected.")
            detections_list = []
        else:
            for det in detections:
                confidence = float(det.conf.item())
                if confidence < conf_threshold:
                    continue 
        
                xyxy = det.xyxy.cpu().numpy().squeeze()
                xmin, ymin, xmax, ymax = xyxy.astype(int).tolist()
        
                class_idx = int(det.cls.item())
                class_name = labels[class_idx] if class_idx in labels else f"class_{class_idx}"
        
                detection_item = {
                    "bbox": [xmin, ymin, xmax, ymax],
                    "class_id": class_idx,
                    "class_name": class_name,
                    "confidence": confidence,
                }

                detection_items.append(detection_item)

        annotated_image_base64 = None
        if annotate:
            try:
                annotated_frame = draw_detections(frame, detection_items)
                annotated_image_base64 = encode_image_to_base64(annotated_frame)
            except Exception:
                # If drawing/encoding fails, still return detection items with no annotated image,
                # and log the traceback for debugging.
                logger.exception("Failed to create annotated image; returning detections only.")
                annotated_b64 = None

        return detection_items, annotated_image_base64
    except ValueError:
        # Log full traceback for debugging
        logger.exception("Unhandled exception during model inference.")
        # Raise a runtime error with message; caller (API) will convert to 500
        raise RuntimeError("Inference failed; checke server logs for details.")
    
