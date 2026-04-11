import numpy as np
from database.db import get_db

def cosine_similarity(vecA, vecB):
    vecA = np.array(vecA)
    vecB = np.array(vecB)

    return np.dot(vecA, vecB) / (
        np.linalg.norm(vecA) * np.linalg.norm(vecB)
    )

def find_best_match(current_embedding):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT users.id, users.full_name, face_embeddings.embedding
        FROM users
        JOIN face_embeddings ON users.id = face_embeddings.user_id
    """)

    rows = cursor.fetchall()

    best_score = -1
    best_user = None

    for row in rows:
        db_embedding = np.array(eval(row["embedding"]))
        score = cosine_similarity(current_embedding, db_embedding)

        if score > best_score:
            best_score = score
            best_user = {
                "user_id": row["id"],
                "full_name": row["full_name"],
                "score": float(score)
            }

    cursor.close()
    conn.close()

    return best_user