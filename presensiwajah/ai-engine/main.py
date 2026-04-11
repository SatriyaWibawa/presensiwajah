from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from models.mobilefacenet import get_embedding
from database.db import get_db
from services.recognition import find_best_match
from services.attendance_service import has_attended_today, save_attendance
import cv2
import numpy as np
import os

from detectors.face_detector import detect_face

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("debug_faces", exist_ok=True)

@app.post("/extract-embedding")
async def extract_embedding(file: UploadFile = File(...)):
    image_bytes = await file.read()
    npimg = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "image not valid"}

    face = detect_face(img)

    if face is None:
        return {"error": "face not detected"}

    resized_face = cv2.resize(face, (112, 112))

    cv2.imwrite("debug_faces/latest_face.jpg", resized_face)

    embedding = get_embedding(resized_face)

    return {
    "embedding": embedding,
    "length": len(embedding),
    "face_shape": resized_face.shape
    }

@app.post("/register-face")
async def register_face(name: str, file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()
        npimg = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

        if img is None:
            return {"error": "image invalid"}

        face = detect_face(img)
        if face is None:
            return {"error": "face not detected"}

        resized_face = cv2.resize(face, (112, 112))
        embedding = get_embedding(resized_face)

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (employee_id, full_name, department) VALUES (%s,%s,%s)",
            ("EMP001", name, "IT")
        )
        user_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO face_embeddings (user_id, embedding) VALUES (%s,%s)",
            (user_id, str(embedding))
        )

        conn.commit()
        cursor.close()
        conn.close()

        return {"message": f"{name} registered successfully"}

    except Exception as e:
        return {"error": str(e)}

@app.post("/recognize-face")
async def recognize_face(file: UploadFile = File(...)):
    try:
        # read uploaded image
        image_bytes = await file.read()
        npimg = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

        if img is None:
            return {"error": "image invalid"}

        # detect face
        face = detect_face(img)
        if face is None:
            return {"error": "face not detected"}

        # preprocess
        resized_face = cv2.resize(face, (112, 112))

        # embedding
        embedding = get_embedding(resized_face)

        # find best user from database
        result = find_best_match(embedding)

        if result is None:
            return {"error": "no registered users"}

        # threshold sementara (nanti tuning)
        threshold = 0.45

        if result["score"] < threshold:
            return {
                "full_name": result["full_name"],
                "score": result["score"],
                "status": "FACE NOT RECOGNIZED"
            }

        user_id = result["user_id"]

        # duplicate prevention
        if has_attended_today(user_id):
            return {
                "full_name": result["full_name"],
                "score": result["score"],
                "status": "ALREADY ATTENDED"
            }

        # save attendance log
        save_attendance(user_id, result["score"])

        return {
            "full_name": result["full_name"],
            "score": result["score"],
            "status": "ATTENDANCE SAVED"
        }

    except Exception as e:
        return {"error": str(e)}