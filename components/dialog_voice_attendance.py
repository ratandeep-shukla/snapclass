
import streamlit as st
from datetime import datetime

from database.config import supabase
from database.db import (
    get_student_voice_embedding,
    create_attendance
)

from pipelines.voice_pipeline import (
    get_voice_embedding,
    verify_student_voice,
    process_bulk_audio
)


# ==================================================
# INDIVIDUAL STUDENT VOICE ATTENDANCE
# ==================================================

@st.dialog("Mark Attendance with Voice")
def student_voice_attendance_dialog(student_id, subject_id):

    st.write(
        "Record your voice to verify your identity "
        "and mark your attendance."
    )

    st.info(
        "Please speak clearly for at least 5-10 seconds "
        "in a quiet environment."
    )

    audio_data = st.audio_input("Record your voice")

    if st.button(
        "Verify Voice & Mark Attendance",
        type="primary",
        use_container_width=True
    ):

        if audio_data is None:
            st.warning("Please record your voice first.")
            return

        try:
            with st.spinner("Verifying your voice..."):

                stored_embedding = get_student_voice_embedding(
                    student_id
                )

                if not stored_embedding:
                    st.error(
                        "Your voice profile is not registered. "
                        "Please register your voice first."
                    )
                    return

                new_embedding = get_voice_embedding(
                    audio_data.read()
                )

                if new_embedding is None:
                    st.error("Could not process your recording.")
                    return

                verified, similarity = verify_student_voice(
                    new_embedding,
                    stored_embedding,
                    threshold=0.65
                )

                if not verified:
                    st.error(
                        f"Voice verification failed. "
                        f"Similarity: {similarity:.2f}"
                    )
                    return

                attendance_data = [{
                    "student_id": student_id,
                    "subject_id": subject_id,
                    "timestamp": datetime.now().astimezone().isoformat(),
                    "is_present": True
                }]

                create_attendance(attendance_data)

                st.success(
                    "Voice verified! Attendance marked successfully."
                )

                st.write(
                    f"Voice similarity: {similarity:.2f}"
                )

        except Exception as e:
            st.error(f"Attendance error: {e}")


# ==================================================
# TEACHER BULK CLASSROOM VOICE ATTENDANCE
# ==================================================

@st.dialog("Classroom Voice Attendance")
def voice_attendance_dialog(subject_id):

    st.write(
        "Record classroom audio to identify enrolled students "
        "and mark their attendance."
    )

    st.info(
        "Make sure students speak clearly and there is "
        "minimal background noise."
    )

    audio_data = st.audio_input(
        "Record classroom audio"
    )

    if st.button(
        "Process Voice Attendance",
        type="primary",
        use_container_width=True
    ):

        if audio_data is None:
            st.warning("Please record classroom audio first.")
            return

        try:
            with st.spinner("Identifying students..."):

                response = (
                    supabase.table("subject_students")
                    .select("*, students(*)")
                    .eq("subject_id", subject_id)
                    .execute()
                )

                enrolled_students = response.data

                if not enrolled_students:
                    st.warning(
                        "No students enrolled in this subject."
                    )
                    return

                candidates_dict = {}

                for node in enrolled_students:

                    student = node.get("students")

                    if not student:
                        continue

                    embedding = student.get("voice_embedding")

                    if embedding:
                        candidates_dict[
                            student["student_id"]
                        ] = embedding

                if not candidates_dict:
                    st.warning(
                        "No enrolled students have registered "
                        "voice profiles."
                    )
                    return

                identified_results = process_bulk_audio(
                    audio_data.read(),
                    candidates_dict
                )

                attendance_to_log = []
                results = []

                timestamp = datetime.now().astimezone().isoformat()

                for node in enrolled_students:

                    student = node["students"]

                    student_id = student["student_id"]

                    score = identified_results.get(student_id)

                    is_present = score is not None

                    results.append({
                        "Name": student["name"],
                        "ID": student_id,
                        "Similarity": (
                            round(float(score), 3)
                            if is_present else "-"
                        ),
                        "Status": (
                            "Present" if is_present else "Absent"
                        )
                    })

                    attendance_to_log.append({
                        "student_id": student_id,
                        "subject_id": subject_id,
                        "timestamp": timestamp,
                        "is_present": bool(is_present)
                    })

                create_attendance(attendance_to_log)

                st.success(
                    "Classroom voice attendance saved successfully!"
                )

                st.subheader("Attendance Results")

                st.dataframe(
                    results,
                    use_container_width=True,
                    hide_index=True
                )

        except Exception as e:
            st.error(
                f"Voice attendance failed: {e}"
            )
