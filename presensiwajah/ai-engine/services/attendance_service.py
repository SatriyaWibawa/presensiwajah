from database.db import get_db
from datetime import date

def has_attended_today(user_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id FROM attendance_logs
        WHERE user_id = %s AND DATE(attendance_time) = %s
        """,
        (user_id, date.today())
    )

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result is not None


def save_attendance(user_id, score):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO attendance_logs (user_id, similarity_score, status)
        VALUES (%s, %s, %s)
        """,
        (user_id, score, "HADIR")
    )

    conn.commit()
    cursor.close()
    conn.close()