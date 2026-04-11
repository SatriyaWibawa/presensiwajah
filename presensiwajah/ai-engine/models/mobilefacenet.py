import onnxruntime as ort
import numpy as np
import cv2

session = ort.InferenceSession("models/mobilefacenet.onnx")

def get_embedding(face_img):
    # BGR -> RGB
    rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)

    # normalize ke [-1, 1]
    normalized = rgb.astype(np.float32) / 255.0
    normalized = (normalized - 0.5) / 0.5

    # HWC -> CHW
    input_tensor = np.transpose(normalized, (2, 0, 1))

    # add batch dimension
    input_tensor = np.expand_dims(input_tensor, axis=0).astype(np.float32)

    input_name = session.get_inputs()[0].name
    output = session.run(None, {input_name: input_tensor})[0]

    embedding = output[0]

    # optional L2 normalize (recommended)
    embedding = embedding / np.linalg.norm(embedding)

    return embedding.tolist()