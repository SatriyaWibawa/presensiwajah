from ultralytics import YOLO

model = YOLO("yolov8n.pt")

def detect_face(img):
    results = model(img)
    boxes = results[0].boxes.xyxy.cpu().numpy()

    if len(boxes) == 0:
        return None

    x1, y1, x2, y2 = boxes[0].astype(int)
    face = img[y1:y2, x1:x2]

    return face