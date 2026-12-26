# tf_to_tflite.py
import tensorflow as tf

# Load the SavedModel
converter = tf.lite.TFLiteConverter.from_saved_model("models/yolov8s_weed_tf")

# Optimize for edge device (optional)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

# Convert to TFLite
tflite_model = converter.convert()

# Save to file
with open("models/yolov8s_weed.tflite", "wb") as f:
    f.write(tflite_model)
