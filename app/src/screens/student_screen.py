import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from PIL import Image
import numpy as np
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject, enroll_student_to_subject
from src.database.config import supabase

from src.screens.student_auth_views import student_sign_in_view
from src.screens.student_dashboard_views import join_link_dialog, student_dashboard_view

def load_student_overview(student_id):
    """The student's subjects with attendance. Same counting as before the redesign.

    Returns [{"subject_id", "name", "subject_code", "section", "attended", "total",
              "history": [(timestamp, is_present), ...] newest first}].
    """
    subjects = get_student_subjects(student_id)
    logs = get_student_attendance(student_id)

    stats_map = {}
    for log in logs:
        sid = log['subject_id']
        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0, "history": []}
        stats_map[sid]['total'] += 1
        if log.get('is_present'):
            stats_map[sid]['attended'] += 1
        stats_map[sid]['history'].append((log.get('timestamp'), bool(log.get('is_present'))))

    overview = []
    for sub_node in subjects:
        sub = sub_node['subjects']
        stats = stats_map.get(sub['subject_id'], {"total": 0, "attended": 0, "history": []})
        overview.append({
            "subject_id": sub['subject_id'],
            "name": sub['name'],
            "subject_code": sub['subject_code'],
            "section": sub['section'],
            "attended": stats['attended'],
            "total": stats['total'],
            "history": sorted(stats['history'], key=lambda h: h[0] or "", reverse=True),
        })
    return overview


def lookup_join_code(join_code):
    """Same lookups the enroll dialogs made. Returns (outcome, subject).

    outcome: "ok", "not_found" or "already".
    """
    res = supabase.table('subjects').select('subject_id, name, subject_code').eq('subject_code', join_code).execute()
    if not res.data:
        return "not_found", None
    subject = res.data[0]

    student_id = st.session_state.student_data['student_id']
    check = supabase.table('subject_students').select('*').eq('subject_id', subject['subject_id']).eq('student_id', student_id).execute()
    if check.data:
        return "already", subject
    return "ok", subject


def join_subject(subject_id):
    try:
        enroll_student_to_subject(st.session_state.student_data['student_id'], subject_id)
        return True
    except Exception:
        return False


def leave_subject(subject_id):
    try:
        unenroll_student_to_subject(st.session_state.student_data['student_id'], subject_id)
        return True
    except Exception:
        return False


def sign_out_student():
    st.session_state['is_logged_in'] = False
    del st.session_state.student_data


def student_dashboard():
    student_data = st.session_state.student_data
    try:
        with st.spinner("Loading your subjects…"):
            overview = load_student_overview(student_data['student_id'])
        error = False
    except Exception:
        overview, error = [], True
    student_dashboard_view(student_data['name'], overview, error,
                           lookup_join_code, join_subject, leave_subject, sign_out_student)


def open_join_link(join_code):
    """A join link (?join-code=...) opened by a signed-in student."""
    join_link_dialog(join_code, lookup_join_code, join_subject)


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

    student_sign_in_view(identify_student, register_student, sign_in_student,
                         join_code=st.query_params.get('join-code'))
