import onnxruntime as ort

MODEL_PATH = "models/yolov8s_weed.onnx"

# Load ONNX model using CPU execution provider
session = ort.InferenceSession(
    MODEL_PATH,
    provider=["CPUExecutionProvider"]
)

print("== Model Information ==")

print("\nExecution providers:")
print(session.get_providers())


print("== Input Information ==")

for input_tensor in session.get_inputs():
    print("Name: ", input_tensor.name)
    print("Shape: ", input_tensor.shape)
    print("Type: ", input_tensor.type)

print("== Output Information ==")

for output_tensor in session.get_outputs():
    print("Name: ", output_tensor.name)
    print("Shape: ", output_tensor.shape)
    print("Type: ", output_tensor.type)

print("== Model Metadata ==")

metadata = session.get_modelmeta()

print("Description: ", metadata.description)
print("Version: ", metadata.version)
print("Custom metadata:")

for key, value in metadata.custom_metadata_map.items():
    print(f"{key} : {value}")

print("=== END ====")