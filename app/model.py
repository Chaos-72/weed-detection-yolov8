from pathlib import Path
import os
import base64
import logging
import ast

import numpy as np
import cv2
import onnxruntime as ort

logger = logging.getLogger("app.model")


# 1. Model Configuration

REPO_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = Path(
    os.getenv(
        "MODEL_PATH",
        str(REPO_ROOT / "models/yolov8s_weed.onnx")
    )
)

INPUT_WIDTH = 640
INPUT_HEIGHT = 640

MODEL_CONF_THRESHOLD = 0.25
NMS_IOU_THRESHOLD = 0.7
MAX_DETECTIONS = 300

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

# 2. Load ONNX model

model = None
labels = {}
_model_load_error = None

input_name = None
output_name = None

try:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found at {MODEL_PATH}"
        )

    logger.info(f"Loading {MODEL_PATH} for ONNX Runtime inference...")

    model = ort.InferenceSession(
        str(MODEL_PATH),
        providers=["CPUExecutionProvider"]
    )

    input_name = model.get_inputs()[0].name
    output_name = model.get_outputs()[0].name

    metadata = model.get_modelmeta().custom_metadata_map

    names_metadata = metadata.get("names")

    if names_metadata:
        labels = ast.literal_eval(names_metadata)

        # Ensure class IDs are integers and class names are string

        labels = {
            int(class_id): str(class_name)
            for class_id, class_name in labels.items()
        }

    logger.info(f"Model loaded successfully.")
    logger.info(f"Available labels: {labels}")

except Exception as e:
    _model_load_error = e
    logger.exception("Failed to load ONNX model.")


# 3. Image decoding

def load_image_from_bytes(image_bytes: bytes) -> np.ndarray:
    """
    Decode uploaded image bytes into a BGR OpenCV image.
    """

    if not image_bytes:
        raise ValueError("Empty image bytes provided")

    image_array = np.frombuffer(image_bytes, np.uint8)

    frame = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if frame is None:
        raise ValueError(
            "Unable to decode image bytes.."
            "Make sure the upload is valid image file."
        )

    return frame


# 4. Letterbox preprocessing

def letterbox(
        image: np.ndarray,
        new_shape: tuple = (640, 640),
        color: tuple = (114, 114, 114),
):
    """
    Resize image while maintaining aspect ration and adding padding.

    Returs:
        padded_image
        ratio
        (dw, dh) paddding
    """

    original_height, original_width = image.shape[: 2]

    new_height, new_width = new_shape

    ratio = min(new_width/original_width, new_height/ original_height)

    resized_width = round(original_width * ratio)
    resized_height = round(original_height * ratio)

    dw = new_width - resized_width
    dh = new_height - resized_height

    dw /=2
    dh /=2

    if (original_width, original_height) != (resized_width, resized_height):
        image = cv2.resize(
            image,
            (resized_width, resized_height),
            interpolation=cv2.INTER_LINEAR
        )

    top = round(dh - 0.1)
    bottom = round(dh + 0.1)

    left = round(dw - 0.1)
    right = round(dw + 0.1)

    image = cv2.copyMakeBorder(
        image, 
        top,
        bottom,
        left,
        right,
        cv2.BORDER_CONSTANT,
        value=color
    )

    return image, ratio, (dw, dh)



def preprocess_image(frame: np.ndarray):
    """
    Convert BGR image into YOLO ONNX input tensor.
    """

    resized, ratio, padding = letterbox(
        frame, 
        (INPUT_HEIGHT, INPUT_WIDTH)
    )

    # BGR -> RBG
    image = cv2.cvtColor(
        resized,
        cv2.COLOR_BGR2RGB
    )

    # HMC -> CHW
    image = image.transpose(2, 0, 1)

    # Add batch dimension
    image = np.expand_dims(image, axis=0)

    # Convert to float32 and normalise
    image = np.ascontiguousarray(
        image,
        dtype=np.float32
    ) / 255.0

    return image, ratio, padding



# 5. Non-Maximum Suppression

def apply_nms(
        predictions: np.ndarray,
        conf_threshold: float = 0.25,
        iou_threshold: float = 0.7
):
    """
    Apply class-aware Non-Maximum Suppression.

    YOLOv8 output format:
        [cx, cy, width, height, class_scores...]
    
    Returns:
        Selected predicions rows.
    """

    if predictions.size == 0:
        return np.empty((0, predictions.shape[1]))

    boxes = predictions[:, :4]

    class_scores = predictions[:, 4:]

    class_ids = np.argmax(class_scores, axis=1)

    confidence = np.max(class_scores, axis=1)

    # Match Ultralytics default internal confidence threshold

    valid_mask = confidence >= conf_threshold

    boxes = boxes[valid_mask]
    class_ids = class_ids[valid_mask]
    confidence = confidence[valid_mask]

    if len(boxes) == 0:
        return np.empty((0, predictions.shape[1]))

    # Convert xywh center format to xyxy format
    xyxy_boxes = np.empty_like(boxes)

    xyxy_boxes[:, 0] = boxes[: , 0] - boxes[:, 2] / 2
    xyxy_boxes[:, 1] = boxes[: , 1] - boxes[:, 3] / 2
    xyxy_boxes[:, 2] = boxes[: , 0] + boxes[:, 2] / 2
    xyxy_boxes[:, 3] = boxes[: , 1] + boxes[:, 3] / 2

    selected_indices = []

    # Perform NMS separately on each class
    for class_id in np.unique(class_ids):
        class_mask = class_ids == class_id

        class_boxes = xyxy_boxes[class_mask]
        class_scores = confidence[class_mask]

        # OpenCV expects [x, y, width, height]

        nms_boxes = [
            [
                float(box[0]),
                float(box[1]),
                float(box[2] - box[0]),
                float(box[3] - box[1]),
            ]
            for box in class_boxes
        ]

        indices = cv2.dnn.NMSBoxes(
            nms_boxes,
            class_scores.tolist(),
            conf_threshold,
            iou_threshold
        )

        if len(indices) > 0:
            local_indices = np.array(indices).flatten()

            original_indices = np.where(class_mask)[0]

            selected_indices.extend(
                original_indices[local_indices].tolist()
            )

    if not selected_indices:
        return np.empty((0, predictions.shape[1]))

    selected_indices = sorted(
        selected_indices,
        key=lambda idx: confidence[idx],
        reverse=True
    )

    selected_predictions = np.column_stack(
        (
            xyxy_boxes[selected_indices],
            class_ids[selected_indices],
            confidence[selected_indices],
        )
    )

    return selected_predictions

# 6. Bounding box scaling

def scale_boxes(
        boxes: np.ndarray,
        original_shape: tuple,
        ratio: float,
        padding: tuple
):
    """

    Scale bounding boxes from latterboxed image coordinates back to original image coordinates.
    """

    original_height, original_width = original_shape[: 2]

    dw, dh = padding

    scaled_boxes = boxes.copy()

    scaled_boxes[:, [0, 2]] -= dw
    scaled_boxes[:, [1, 3]] -= dh

    scaled_boxes[:, :4] /=ratio

    scaled_boxes[:, [0, 2]] = np.clip(
        scaled_boxes[:, [0, 2]],
        0,
        original_width
    )

    scaled_boxes[:, [1, 3]] = np.clip(
                scaled_boxes[:, [1, 3]],
                0,
                original_height
    )

    return scaled_boxes


# Draw detections

def draw_detections(
        frame: np.ndarray,
        detection_items: list[dict],
) -> np.ndarray:

    annotated = frame.copy()

    for item in detection_items:
        xmin, ymin, xmax, ymax = item["bbox"]
        class_idx = item["class_id"]
        label = item["class_name"]
        confidence = item["confidence"]
        color = bbox_colors[class_idx % len(bbox_colors)]

        cv2.rectangle(
            annotated,
            (xmin, ymin),
            (xmax, ymax),
            color,
            thickness=2
        )

        label_text = f"{label} : {confidence: .2f}"

        text_size, baseline = cv2.getTextSize(
            label_text,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            1
        )

        label_ymin = max(ymin, text_size[1] + 10)

        cv2.rectangle(
            annotated,
            (
                xmin,
                label_ymin - text_size[1] - 10
            ),
            (
                xmin + text_size[0],
                label_ymin + baseline - 10
            ),
            color,
            thickness=cv2.FILLED
        )

        cv2.putText(
            annotated,
            label_text,
            (xmin, label_ymin - 7),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 0),
            thickness=1
        )

    return annotated


# 8. Base64 image enccoding

def encode_image_to_base64(image: np.ndarray) -> str:
    success, encoded_image = cv2.imencode(
        ".jpg",
        image
    )

    if not success:
        raise RuntimeError(
            "Failed to encode annotated image to JPEG"
        )

    return base64.b64encode(
        encoded_image.tobytes()
    ).decode("utf-8")


# 9. Main prediction function

def predict_from_bytes(
    image_bytes: bytes,
    conf_threshold: float = 0.5,
    annotate: bool = True
) -> tuple[list[dict], str | None]:

    if _model_load_error is not None:
        raise RuntimeError(f"Model load error: {_model_load_error}")
    
    if model is None:
        raise RuntimeError("Model is not available.")

    try:
        # Decode image
        frame = load_image_from_bytes(image_bytes)

        # Preprocess image
        input_tensor, ratio, padding = preprocess_image(frame)

        # Run ONNX Runtime inference
        outputs = model.run(
            [output_name],
            {input_name: input_tensor}
        )

        # Output shape: [1, 6, 8400]
        predictions = outputs[0][0].T

        # Apply class-aware NMS
        nms_results = apply_nms(
            predictions,
            conf_threshold=MODEL_CONF_THRESHOLD,
            iou_threshold=NMS_IOU_THRESHOLD
        )

        detection_items = []

        if len(nms_results) > 0:
            boxes = nms_results[: , : 4]

            # Scale boxes back to original image dimension

            boxes = scale_boxes(
                boxes,
                frame.shape,
                ratio,
                padding
            )

            class_ids = nms_results[: , 4].astype(int)

            confidence = nms_results[:, 5]

            for box, class_id, confidence in zip(
                boxes,
                class_ids,
                confidence
            ):
                # Apply user-selected confidence threhold
                if confidence < conf_threshold:
                    continue

                xmin, ymin, xmax, ymax = box.astype(int).tolist()

                detection_items.append(
                    {
                        "bbox": [xmin, ymin, xmax, ymax],
                        "class_id": int(class_id),
                        "class_name": labels.get(
                            int(class_id),
                            f"class_{class_id}"
                        ),
                        "confidence": float(confidence)
                    }
                )

        annotated_image_base64 = None

        if annotate:
            annotated_frame = draw_detections(
                frame,
                detection_items
            )

            annotated_image_base64 = encode_image_to_base64(
                annotated_frame
            )

        return detection_items, annotated_image_base64

    except ValueError: 
        logger.exception("Image preocessing failed")
        raise

    except Exception as e:
        logger.exception("inference failed.")
        raise RuntimeError(
            "Inferecen failed; check server logs for details"
        ) from e
