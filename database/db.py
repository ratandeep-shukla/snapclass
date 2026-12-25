
from database.config import supabase
import bcrypt


# ==========================================
# PASSWORD FUNCTIONS
# ==========================================

def hash_pass(pwd):
    return bcrypt.hashpw(
        pwd.encode(),
        bcrypt.gensalt()
    ).decode()


def check_pass(pwd, hashed):
    return bcrypt.checkpw(
        pwd.encode(),
        hashed.encode()
    )


# ==========================================
# TEACHER FUNCTIONS
# ==========================================

def check_teacher_exists(username):
    response = (
        supabase.table("teachers")
        .select("username")
        .eq("username", username)
        .execute()
    )

    return len(response.data) > 0


def create_teacher(username, password, name):
    data = {
        "username": username,
        "password": hash_pass(password),
        "name": name
    }

    response = (
        supabase.table("teachers")
        .insert(data)
        .execute()
    )

    return response.data


def teacher_login(username, password):
    response = (
        supabase.table("teachers")
        .select("*")
        .eq("username", username)
        .execute()
    )

    if response.data:
        teacher = response.data[0]

        if check_pass(password, teacher["password"]):
            return teacher

    return None


# ==========================================
# STUDENT FUNCTIONS
# ==========================================

def get_all_students():
    response = (
        supabase.table("students")
        .select("*")
        .execute()
    )

    return response.data


def create_student(
    new_name,
    face_embedding=None,
    voice_embedding=None
):
    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding
    }

    response = (
        supabase.table("students")
        .insert(data)
        .execute()
    )

    return response.data


# ==========================================
# SUBJECT FUNCTIONS
# ==========================================

def create_subject(subject_code, name, section, teacher_id):
    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id
    }

    response = (
        supabase.table("subjects")
        .insert(data)
        .execute()
    )

    return response.data


def get_teacher_subjects(teacher_id):
    response = (
        supabase.table("subjects")
        .select(
            "*, subject_students(count), attendance_logs(timestamp)"
        )
        .eq("teacher_id", teacher_id)
        .execute()
    )

    subjects = response.data

    for sub in subjects:
        student_data = sub.get("subject_students", [])

        sub["total_students"] = (
            student_data[0].get("count", 0)
            if student_data else 0
        )

        attendance = sub.get("attendance_logs", [])

        unique_sessions = len(
            set(log["timestamp"] for log in attendance)
        )

        sub["total_classes"] = unique_sessions

        sub.pop("subject_students", None)
        sub.pop("attendance_logs", None)

    return subjects


def get_student_subjects(student_id):
    response = (
        supabase.table("subject_students")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )

    return response.data


# ==========================================
# SUBJECT ENROLLMENT FUNCTIONS
# ==========================================

def enroll_student_to_subject(student_id, subject_id):
    data = {
        "student_id": student_id,
        "subject_id": subject_id
    }

    response = (
        supabase.table("subject_students")
        .insert(data)
        .execute()
    )

    return response.data


def unenroll_student_to_subject(student_id, subject_id):
    response = (
        supabase.table("subject_students")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )

    return response.data


# ==========================================
# ATTENDANCE FUNCTIONS
# ==========================================

def get_student_attendance(student_id):
    response = (
        supabase.table("attendance_logs")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )

    return response.data


def create_attendance(logs):
    response = (
        supabase.table("attendance_logs")
        .insert(logs)
        .execute()
    )

    return response.data


def get_attendance_for_teacher(teacher_id):
    response = (
        supabase.table("attendance_logs")
        .select("*, subjects!inner(*)")
        .eq("subjects.teacher_id", teacher_id)
        .execute()
    )

    return response.data


# ==========================================
# STUDENT VOICE FUNCTIONS
# ==========================================

def get_student_voice_embedding(student_id):
    try:
        response = (
            supabase.table("students")
            .select("voice_embedding")
            .eq("student_id", student_id)
            .execute()
        )

        if response.data:
            return response.data[0].get("voice_embedding")

        return None

    except Exception as e:
        print(f"Error fetching voice embedding: {e}")
        raise


def update_student_voice_embedding(student_id, voice_embedding):
    try:
        if voice_embedding is None:
            raise ValueError("Voice embedding cannot be empty.")

        response = (
            supabase.table("students")
            .update({
                "voice_embedding": voice_embedding
            })
            .eq("student_id", student_id)
            .select("student_id, voice_embedding")
            .execute()
        )

        if not response.data:
            raise Exception(
                "No student record was updated. "
                "Check the student_id in Supabase."
            )

        return response.data

    except Exception as e:
        print(f"Error updating voice embedding: {e}")
        raise


# ==========================================
# ATTENDANCE DUPLICATE CHECK
# ==========================================

def check_existing_attendance(student_id, subject_id):
    response = (
        supabase.table("attendance_logs")
        .select("id")
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .limit(1)
        .execute()
    )

    return len(response.data) > 0
