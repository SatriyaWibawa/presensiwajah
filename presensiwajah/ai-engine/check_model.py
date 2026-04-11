import onnxruntime as ort

session = ort.InferenceSession("models/mobilefacenet.onnx")

print("INPUT:")
for inp in session.get_inputs():
    print(inp.name, inp.shape)

print("\\nOUTPUT:")
for out in session.get_outputs():
    print(out.name, out.shape)