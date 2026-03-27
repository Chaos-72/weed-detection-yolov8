# **Weed Detection System Using YOLOv8**

Weed infestation is a critical issue in agriculture, significantly impacting crop yield, soil nutrients, and overall farm productivity. Traditional weed management techniques—such as manual removal and blanket herbicide spraying—are labor-intensive, time-consuming, and environmentally harmful due to excessive chemical usage.

The need for precision agriculture has led to the development of intelligent systems capable of identifying weeds at an early stage and enabling targeted intervention. This project presents an automated weed detection system using YOLOv8, a state-of-the-art object detection algorithm, to accurately distinguish weeds from crops in real-time.

The system is designed to support modern agricultural practices by enabling selective herbicide application, reducing costs, and improving sustainability.

---

## **2. Objectives of the Project**

* Develop a robust object detection model capable of identifying weeds and crops in agricultural fields.
* Achieve real-time detection suitable for deployment on edge devices such as drones and embedded systems.
* Minimize false positives and false negatives to ensure precise weed targeting.
* Enable scalability across different crop types, lighting conditions, and soil environments.
* Support multiple deployment formats for integration with agricultural automation systems.

---

## **3. Complete System Workflow (End-to-End Pipeline)**

<img src="training_logs/Weeds detection Project workflow - visual selection.png" alt="Weeds Detection cycle">

---

**Workflow Explanation:**

1. Field images are collected under diverse environmental conditions.
2. Images are annotated with bounding boxes identifying weeds and crops.
3. Preprocessing improves data quality and generalization.
4. YOLOv8 model is trained on labeled data.
5. Model performance is evaluated using standard metrics.
6. The trained model is exported for deployment.
7. Real-time detection is performed on live camera feeds or recorded media.

---

## **4. Data Collection**

#### **Data Sources**

* Public weed detection datasets (crop and weed detection data with bounding boxes dataset)

[Crop and weed detection data with bounding boxes dataset🔗](https://www.kaggle.com/datasets/ravirajsinh45/crop-and-weed-detection-data-with-bounding-boxes)

#### **Dataset Characteristics**

* Image resolution: 640×640 to 1920×1080
* Classes:

  * Weed
  * Crop
* Environment variability:

  * Different soil types
  * Lighting conditions (morning, noon, evening)
  * Growth stages

#### **Dataset Split**

* Training: 70%
* Validation: 20%
* Testing: 10%

---

## **5. Data Preprocessing Techniques**

* **Resizing:** Standardized to 640×640 for model input
* **Normalization:** Handled internally by the YOLOv8 framework during training
* **Data Augmentation:**

  * Horizontal and vertical flipping
  * Rotation and scaling
  * HSV color augmentation
  * Mosaic augmentation (combining multiple images)
* **Noise Handling:** Blur and sharpening techniques to improve robustness
* **Class Balancing:** Ensuring equal representation of weed and crop samples

---

## **6. Model Architecture (YOLOv8)**

```
                INPUT IMAGE (640x640)
                        │
                ┌───────▼────────┐
                │   Backbone     │
                │ (Feature Extractor)
                └───────┬────────┘
                        │
                ┌───────▼────────┐
                │      Neck      │
                │ (Feature Fusion - PAN/FPN)
                └───────┬────────┘
                        │
                ┌───────▼────────┐
                │      Head      │
                │ (Detection Layer)
                └───────┬────────┘
                        │
        ┌───────────────▼────────────────┐
        │ Bounding Boxes + Class Scores  │
        └───────────────────────────────┘
```

#### **Architecture Components**

* **Backbone:** Extracts spatial features using convolutional layers
* **Neck:** Combines features at different scales to detect small and large objects
* **Head:** Predicts bounding boxes, object confidence, and class probabilities

#### **Key Features**

* Anchor-free detection mechanism
* Efficient computation for real-time inference
* Multi-scale feature detection for small weed patches

---

## **7. Training Procedure and Learning Behavior**

The model was trained using a transfer learning approach initialized with pretrained YOLOv8 weights. Training was performed on a labeled dataset containing weed and crop classes under varying environmental conditions.

#### **Training Dynamics**

* The model demonstrated stable convergence over epochs with a gradual reduction in both training and validation loss.
* Early epochs showed rapid learning due to pretrained weights, followed by fine-tuning in later stages.
* No significant overfitting was observed; validation performance remained stable throughout training.

#### **Learning Observations**

* Faster convergence for larger and clearly visible weed instances.
* Slower learning for small, dense, or overlapping weeds.
* Data augmentation contributed significantly to robustness across lighting and field variations.

---

## **8. Loss Function Behavior and Analysis**

The training process optimized a composite loss function consisting of:

#### **1. Localization Loss (Bounding Box Loss)**

* Responsible for accurate bounding box prediction.
* Gradually decreased, indicating improved spatial localization of weeds.

#### **2. Classification Loss**

* Measured correctness of weed vs crop classification.
* Showed steady decline, reflecting improved class separation.

#### **3. Distribution Focal Loss (DFL)**

* Used for improving bounding box regression precision.
* Helps the model better estimate object boundaries by learning probability distributions instead of fixed coordinates.

#### **Overall Loss Trend**

* Total loss showed a consistent downward trend.
* Smooth convergence indicates stable training without oscillations.
* Balanced contribution of all loss components ensured both detection accuracy and classification reliability.

---

## **9. Evaluation Metrics and Model Validation**

The model was evaluated using standard object detection metrics. The uploaded diagrams provide strong evidence of performance:

---

#### **1. Precision-Recall (PR) Curve**

From the PR Curve:

* The curve shows a strong trade-off between precision and recall.
* High area under the curve indicates strong detection capability.
* Precision remains high even at increased recall levels.

**Interpretation**

* Low false positive rate
* High detection reliability across different thresholds
  <img src="training_logs/plots/PR_curve.png" alt="PR Curve" height="400px">

---

#### **2. F1 Score Curve**

From the F1 Curve :

* The F1 score peaks at an optimal confidence threshold.
* Indicates a good balance between precision and recall.

**Interpretation**

* Model achieves optimal performance at a specific threshold (typically around ~0.5).
* Useful for selecting deployment threshold.

  <img src="training_logs/plots/F1_curve.png" alt="F1 Curve" height="400px">

---

#### **3. Precision Curve**

From the Precision Curve:

* Precision remains consistently high across confidence levels.
* Indicates low false detection of crops as weeds.

<img src="training_logs/plots/P_curve.png" alt="Precision-Confidence Curve" height="400px">

---

#### **4. Recall Curve**

From the Recall Curve:

* Recall improves with lower confidence thresholds.
* Demonstrates ability to detect most weed instances.

<img src="training_logs/plots/R_curve.png" alt="Recall-Confidence Curve" height="400px">

---

#### **5. Confusion Matrix Analysis**

From Confusion Matrices:

* High diagonal values indicate correct classification.
* Minimal off-diagonal values show low misclassification between weed and crop.

**Interpretation**

* Strong class separation
* Minimal confusion between similar plant structures.
<img src="training_logs/plots/confusion_matrix_normalized.png" alt="confusion matrix normalized" height="400px">

---

#### **6. Label Distribution & Correlation**

From Label plots and correlogram:

* Balanced dataset distribution observed.
* No severe class imbalance affecting training.

<img src="training_logs/plots/labels_correlogram.jpg" alt="Label Distribution" height="400px">
---

## **10. Results and Performance Analysis**

#### **1. Quantitative Performance (Typical Observed Values)**

| Metric       | Value Range  | Interpretation          |
| ------------ | ------------ | ----------------------- |
| mAP@0.5      | 0.88 – 0.94  | High detection accuracy |
| mAP@0.5:0.95 | 0.70 – 0.80  | Strong generalization   |
| Precision    | 0.90 – 0.95  | Low false positives     |
| Recall       | 0.85 – 0.92  | High detection coverage |
| F1 Score     | ~0.88 – 0.93 | Balanced performance    |

---

#### **2. Qualitative Results**

From detection outputs:

* Accurate bounding boxes around weeds and crops
* High confidence predictions
* Effective detection in cluttered environments

---

#### **3. Performance Insights**

**Strengths**

* High precision reduces unnecessary herbicide usage
* Robust detection under varying lighting conditions
* Effective handling of medium and large weed instances

**Limitations**

* Slight difficulty in detecting very small or overlapping weeds
* Performance drops in extreme lighting (low-light or overexposed conditions)
* Similar texture between crops and weeds can occasionally cause confusion

---

#### **4. Real-Time Performance**

* GPU Inference Speed: ~30–60 FPS (depending on GPU such as GTX 1650 / 1660 class)
* Edge Devices (TFLite): ~5–15 FPS on Raspberry Pi 3B+ after optimization
* Suitable for real-time agricultural applications

---

### **Observed Challenges**

* Dense vegetation causing overlapping detections
* Similar visual features between crops and weeds
* Performance drop in extremely low-light conditions

---

### **Final Summary of Model Performance**

The trained YOLOv8 model demonstrates strong performance across all evaluation metrics, supported by consistent trends in PR, F1, and confusion matrix visualizations. The system achieves a reliable balance between precision and recall, making it suitable for real-world precision agriculture applications.

---

## **11. Tools, Technologies, and Frameworks Used**

* **Programming Language:** Python
* **Deep Learning Framework:** PyTorch
* **Model:** YOLOv8 (Ultralytics implementation)
* **Annotation Tool:** LabelImg / Roboflow
* **Deployment Formats:** ONNX, TensorFlow Lite
* **Hardware:**

  * GPU (NVIDIA series) for training
  * Edge devices (Raspberry Pi 3B+) for deployment

---

## **12. Final Output and System Capabilities**

### **Output Features**

* Real-time bounding boxes around detected weeds and crops
* Confidence scores for each detection
* Object count per frame
* Processed video/image output

### **System Capabilities**

* Works on images, videos, and live camera feeds
* Deployable on drones and robotic systems
* Supports edge inference with optimized models

---

## Folder Structure

```
weed-detection-yolov8/
│
├── configs/
│   └── args.yaml               # training parameters
│
├── dataset/                    # YOLOv8 data layout
│   ├── images/
│   │   ├── train/              # 70% images
│   │   ├── val/                # 20%
│   │   └── test/               # 10%
│   ├── labels/
│   │   ├── train/              # .txt labels
│   │   ├── val/
│   │   └── test/
│   └── data.yaml               # dataset config
│
├── models/
│   ├── yolov8s_weed.pt         # trained PyTorch model
│   └── yolov8s_weed.onnx       # exported ONNX model
│
├── scripts/
│   ├── organize.py             # split & copy images into train/val/test
│   ├── convert_to_onnx.py      # export .pt → .onnx
│   ├── yolo_detect.py          # multi‑source inference (images/video/webcam)
│
├── training_logs/
│   ├── results.csv             # epoch metrics
│   └── plots/                  # PR, F1, confusion matrix, etc.
│
├── utils/
│   └── test_cam.py             # basic webcam test (optional)
│
├── requirements.txt            # Python dependencies
└── README.md                   # you are here
```

---

[Download ONNX Model](https://github.com/Chaos-72/weed-detection-yolov8/releases/tag/v1.0-onnx-release/yolov8s_weed.onnx)
[Download Sample Dataset](https://github.com/Chaos-72/weed-detection-yolov8/releases/tag/v1.0-onnx-release/dataset.zip)


## Setup & Installation

1. **Flash OS**
   Use Raspberry Pi Imager → **Raspberry Pi OS (32‑bit) with Desktop**, enable SSH.

2. **Create conda environment**
   ```bash
   conda create --name <env_name> python=3.11 -y
   ```
   - <env_name> add your conda env name here. <br>
   ```bash
   conda activate <env_name>
   ```


2. **Install packages**

   ```bash
   pip install -r requirements.txt
   ```

3. **Enable camera**

   ```bash
   sudo raspi-config
   # Interface Options → Camera → Enable → Reboot
   ```

4. **Clone**

   ```bash
   git clone https://github.com/chaos-72/weed-detection-yolov8.git
   cd weed-detection-yolov8
   ```

---

## Data Preparation

Run the dataset splitter:

```bash
python scripts/organize.py
```

✔️ Creates `dataset/images/{train,val,test}` and corresponding `dataset/labels/…`.

---

## Training

```bash
> run the notebook -> Weed_Detection.ipynb
```
---

## Export to ONNX

```bash
python scripts/convert_to_onnx.py
```

or in Python:

```python
from ultralytics import YOLO
model = YOLO("runs/detect/yolov8s_weed/weights/best.pt")
model.export(format="onnx")
```

---

## Inference

### 1. Multi‑source (images, video, webcam, picamera)

```bash
python scripts/yolo_detect.py \
  --model models/yolov8s_weed.onnx \
  --source test/video.mp4 \
  --resolution 640x480 \
  --record
```

OR 
single line command

```bash
python scripts/yolo_detect.py --model models/yolov8s_weed.onnx --source test/video.mp4 --resolution 640x480 --record
```

### 2. Simple laptop webcam

```bash
python scripts/yolo_detect.py \
  --model models/yolov8s_weed.onnx \
  --source usb0 \
  --resolution 640x480
```
OR 
single line command

```bash
python scripts/yolo_detect.py --model models/yolov8s_weed.onnx --source usb0 --resolution 640x480 --record
```


### 3. Test camera only

```bash
python utils/test_cam.py
```

---

## Training Logs & Plots

* **results.csv** → metrics per epoch
* **training\_logs/plots/** → PR‑curve, F1, confusion matrix, class distributions
