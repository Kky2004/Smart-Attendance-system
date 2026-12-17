import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from PIL import Image
import numpy as np
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject
import time

from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card
from src.screens.student_auth_views import student_sign_in_view

def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"""Welcome, {student_data['name']} """)
        if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data 
            st.rerun()


    st.space()

    c1, c2 =st.columns(2)
    with c1:
        st.header('Your Enrolled Subjects')
    with c2:
        if st.button('Enroll in Subject', type='primary', width='stretch'):
            enroll_dialog()


    st.divider()


    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {"total":0, "attended": 0}

        stats_map[sid]['total'] +=1

        if log.get('is_present'):
            stats_map[sid]['attended'] += 1


    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['subject_id']


        stats = stats_map.get(sid,{"total":0, "attended": 0} )
        def unenroll_button(sid=sid, sub=sub):
                if st.button("Unenroll from tihs course", key=f"unenroll_{sid}", type='tertiary', width='stretch', icon=':material/delete_forever:'):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f'Unenrolled from {sub['name']} successfully!')
                    st.rerun()

        with cols[i % 2]:

            subject_card(
                name = sub['name'],
                code =sub['subject_code'],
                section = sub['section'],
                stats = [
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=unenroll_button
            )
    footer_dashboard()


def identify_student(img):
    """Match a sign-in photo to a student. Same checks as before the redesign."""
    detected, all_ids, num_faces = predict_attendance(img)

    if num_faces == 0:
        return "no_face", None
    if num_faces > 1:
        return "many_faces", None
    if not detected:
        return "unknown", None

    student_id = list(detected.keys())[0]
    all_students = get_all_students()
    student = next((s for s in all_students if s['student_id'] == student_id), None)
    if student:
        return "matched", student
    return "missing_record", None


def register_student(new_name, img, audio_bytes):
    """Create a profile from the sign-in photo. Same steps as before the redesign."""
    encodings = get_face_embeddings(img)
    if not encodings:
        return None, "no_face"

    face_emb = encodings[0].tolist()

    voice_emb = None
    if audio_bytes:
        voice_emb = get_voice_embedding(audio_bytes)

    response_data = create_student(new_name, face_embedding=face_emb, voice_embedding=voice_emb)

    if response_data:
        train_classifier()
        return response_data[0], None
    return None, "save_failed"


def sign_in_student(student):
    st.session_state.is_logged_in = True
    st.session_state.user_role = 'student'
    st.session_state.student_data = student


def student_screen():

    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
        return

    student_sign_in_view(identify_student, register_student, sign_in_student)
