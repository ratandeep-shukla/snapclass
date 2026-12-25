
import streamlit as st
from datetime import datetime

from pipelines.voice_pipeline import (
    get_voice_embedding,
    verify_student_voice
)

from database.db import (
    get_student_voice_embedding,
    create_attendance
)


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
