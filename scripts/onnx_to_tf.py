# onnx_to_tf.py
from onnx_tf.backend import prepare
import onnx

# Load ONNX model
onnx_model = onnx.load("models/yolov8s_weed.onnx")

# Convert to TensorFlow
tf_rep = prepare(onnx_model)

# Export to SavedModel
tf_rep.export_graph("models/yolov8s_weed_tf")
