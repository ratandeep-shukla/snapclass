
import streamlit as st
import time
import numpy as np

from PIL import Image

# UI components
from ui.base_layout import (
    style_background_dashboard,
    style_base_layout
)

from components.header import header_dashboard
from components.footer import footer_dashboard
from components.dialog_enroll import enroll_dialog
from components.subject_card import subject_card
from components.dialog_student_voice import student_voice_attendance_dialog

# Face recognition
from pipelines.face_pipeline import (
    predict_attendance,
    get_face_embeddings,
    train_classifier
)

# Voice recognition
from pipelines.voice_pipeline import get_voice_embedding

# Database
from database.db import (
    get_all_students,
    create_student,
    get_student_subjects,
    get_student_attendance,
    unenroll_student_to_subject,
    get_student_voice_embedding,
    update_student_voice_embedding
)


# ==========================================================
# STUDENT DASHBOARD
# ==========================================================

def student_dashboard():

    student_data = st.session_state.student_data
    student_id = student_data['student_id']

    # ---------------- HEADER ----------------

    c1, c2 = st.columns(
        2,
        vertical_alignment='center',
        gap='xxlarge'
    )

    with c1:
        header_dashboard()

    with c2:
        st.subheader(f"Welcome, {student_data['name']}")

        if st.button(
            "Logout",
            type='secondary',
            key='loginbackbtn',
            shortcut="control+backspace"
        ):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data
            st.rerun()

    st.space()

    # ---------------- SUBJECT HEADER ----------------

    c1, c2 = st.columns(2)

    with c1:
        st.header('Your Enrolled Subjects')

    with c2:
        if st.button(
            'Enroll in Subject',
            type='primary',
            width='stretch'
        ):
            enroll_dialog()

    st.divider()

    # ---------------- FETCH STUDENT DATA ----------------

    with st.spinner('Loading your enrolled subjects...'):

        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    if subjects is None:
        subjects = []

    if logs is None:
        logs = []

    # ---------------- ATTENDANCE STATISTICS ----------------

    stats_map = {}

    for log in logs:

        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {
                "total": 0,
                "attended": 0
            }

        stats_map[sid]['total'] += 1

        if log.get('is_present'):
            stats_map[sid]['attended'] += 1

    # ---------------- DISPLAY SUBJECT CARDS ----------------

    if not subjects:

        st.info(
            "You are not enrolled in any subject yet. "
            "Click 'Enroll in Subject' to get started."
        )

    else:

        cols = st.columns(2)

        for i, sub_node in enumerate(subjects):

            sub = sub_node.get('subjects')

            if not sub:
                continue

            sid = sub['subject_id']

            stats = stats_map.get(
                sid,
                {
                    "total": 0,
                    "attended": 0
                }
            )

            def unenroll_button(subject_id=sid, subject_name=sub['name']):

                if st.button(
                    "Unenroll from this course",
                    type='tertiary',
                    width='stretch',
                    icon=':material/delete_forever:'
                ):

                    unenroll_student_to_subject(
                        student_id,
                        subject_id
                    )

                    st.toast(
                        f"Unenrolled from {subject_name} successfully!"
                    )

                    st.rerun()

            with cols[i % 2]:

                subject_card(
                    name=sub['name'],
                    code=sub['subject_code'],
                    section=sub['section'],

                    stats=[
                        ('📅', 'Total', stats['total']),
                        ('✅', 'Attended', stats['attended'])
                    ],

                    footer_callback=unenroll_button
                )

    # ======================================================
    # INDIVIDUAL VOICE ATTENDANCE
    # ======================================================

    st.divider()

    st.header("🎤 Voice Attendance")

    st.write(
        "Mark your attendance by verifying your registered voice."
    )

    if not subjects:

        st.info("Enroll in a subject before marking attendance.")

    else:

        subject_options = {}

        for item in subjects:

            sub = item.get('subjects')

            if sub:

                label = (
                    f"{sub['name']} "
                    f"({sub['subject_code']}) - "
                    f"{sub['section']}"
                )

                subject_options[label] = sub['subject_id']

        if subject_options:

            selected_subject = st.selectbox(
                "Select the subject for attendance",
                options=list(subject_options.keys()),
                key="voice_attendance_subject"
            )

            selected_subject_id = subject_options[selected_subject]

            if st.button(
                "🎙️ Mark Attendance with Voice",
                type="primary",
                width="stretch"
            ):

                student_voice_attendance_dialog(
                    student_id,
                    selected_subject_id
                )

    # ======================================================
    # VOICE PROFILE REGISTRATION / UPDATE
    # ======================================================

    st.divider()

    st.header("🎙️ Voice Profile")

    st.write(
        "Register your voice so that the system can recognize "
        "you during voice attendance."
    )

    existing_voice = get_student_voice_embedding(student_id)

    if existing_voice:

        st.success("Your voice profile is registered.")

        st.caption(
            "You can record again below to update your voice profile."
        )

    else:

        st.warning(
            "Your voice profile is not registered yet."
        )

    voice_audio = st.audio_input(
        "Record a clear voice sample (5-10 seconds)",
        key="student_voice_registration"
    )

    if st.button(
        "Save / Update Voice Profile",
        type="primary",
        width="stretch"
    ):

        if voice_audio is None:

            st.warning("Please record your voice first.")

        else:

            with st.spinner("Creating your voice profile..."):

                audio_bytes = voice_audio.read()

                embedding = get_voice_embedding(audio_bytes)

                if embedding is not None:

                    try:

                        response = update_student_voice_embedding(
                            student_id,
                            embedding
                        )

                        if response:

                            st.success(
                                "Your voice profile has been saved successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Could not update your voice profile."
                            )

                    except Exception as e:

                        st.error(
                            f"Voice profile update failed: {e}"
                        )

                else:

                    st.error(
                        "Could not process your voice. "
                        "Please record again."
                    )

    # ---------------- FOOTER ----------------

    footer_dashboard()


# ==========================================================
# STUDENT LOGIN AND REGISTRATION
# ==========================================================

def student_screen():

    style_background_dashboard()
    style_base_layout()

    # ---------------- ALREADY LOGGED IN ----------------

    if "student_data" in st.session_state:

        student_dashboard()
        return

    # ---------------- LOGIN HEADER ----------------

    c1, c2 = st.columns(
        2,
        vertical_alignment='center',
        gap='xxlarge'
    )

    with c1:
        header_dashboard()

    with c2:

        if st.button(
            "Go back to Home",
            type='secondary',
            key='loginbackbtn',
            shortcut="control+backspace"
        ):

            st.session_state['login_type'] = None
            st.rerun()

    # ---------------- FACE LOGIN ----------------

    st.header(
        'Login using FaceID',
        text_alignment='center'
    )

    st.space()
    st.space()

    show_registration = False

    photo_source = st.camera_input(
        "Position your face in the center"
    )

    if photo_source:

        img = np.array(Image.open(photo_source))

        with st.spinner('AI is scanning...'):

            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:

                st.warning('Face not found!')

            elif num_faces > 1:

                st.warning('Multiple faces found. '
                           'Please show only one face.')

            else:

                if detected:

                    student_id = list(detected.keys())[0]

                    all_students = get_all_students()

                    student = next(
                        (
                            s for s in all_students
                            if s['student_id'] == student_id
                        ),
                        None
                    )

                    if student:

                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = student

                        st.toast(
                            f'Welcome Back {student["name"]}'
                        )

                        time.sleep(1)
                        st.rerun()

                    else:

                        st.error(
                            "Student profile not found in database."
                        )

                else:

                    st.info(
                        'Face not recognized! '
                        'You might be a new student.'
                    )

                    show_registration = True

    # ======================================================
    # NEW STUDENT REGISTRATION
    # ======================================================

    if show_registration:

        with st.container(border=True):

            st.header('Register New Profile')

            new_name = st.text_input(
                "Enter your name",
                placeholder='E.g. Ratandeep Shukla'
            )

            st.subheader('Optional: Voice Enrollment')

            st.info(
                "Register your voice now to enable "
                "individual voice attendance."
            )

            audio_data = None

            try:

                audio_data = st.audio_input(
                    'Record a short voice sample (5-10 seconds)'
                )

            except Exception:

                st.error('Audio recording failed!')

            if st.button(
                'Create Account',
                type='primary'
            ):

                if not new_name.strip():

                    st.warning('Please enter your name!')

                else:

                    with st.spinner('Creating profile...'):

                        img = np.array(
                            Image.open(photo_source)
                        )

                        encodings = get_face_embeddings(img)

                        if encodings:

                            face_emb = encodings[0].tolist()

                            voice_emb = None

                            if audio_data is not None:

                                voice_emb = get_voice_embedding(
                                    audio_data.read()
                                )

                            response_data = create_student(
                                new_name,
                                face_embedding=face_emb,
                                voice_embedding=voice_emb
                            )

                            if response_data:

                                train_classifier()

                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'

                                st.session_state.student_data = (
                                    response_data[0]
                                )

                                st.toast(
                                    f'Profile Created! Hi {new_name}!'
                                )

                                time.sleep(1)
                                st.rerun()

                            else:

                                st.error(
                                    "Could not create student profile."
                                )

                        else:

                            st.error(
                                "Couldn't capture your facial "
                                "features for registration."
                            )

    # ---------------- FOOTER ----------------

    footer_dashboard()
