import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.database.db import check_teacher_exists, create_teacher, teacher_login, get_teacher_subjects, get_attendance_for_teacher, create_attendance, create_subject

from src.pipelines.face_pipeline import predict_attendance
from src.pipelines.voice_pipeline import process_bulk_audio
import numpy as np

from datetime import datetime

import pandas as pd

from src.database.config import supabase


from src.screens.teacher_auth_views import teacher_sign_in_view, teacher_register_view
from src.screens.teacher_attendance_views import take_attendance_view, teacher_header, teacher_tabs
from src.screens.teacher_subjects_views import subjects_view
from src.screens.teacher_records_views import records_view
from src.ui.elements import state_box
def teacher_screen():

    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type=="login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()





def sign_out_teacher():
    st.session_state['is_logged_in'] = False
    del st.session_state.teacher_data


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    teacher_header(teacher_data['name'], sign_out_teacher)

    tab = teacher_tabs()

    if tab == "take_attendance":
        teacher_tab_take_attendance()
    if tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if tab == "attendance_records":
        teacher_tab_attendance_records()

    footer_dashboard()

def _enrolled_students(subject_id):
    enrolled_res = supabase.table('subject_students').select("*, students(*)").eq('subject_id', subject_id).execute()
    return enrolled_res.data


def detect_from_photos(images, subject_id):
    """Face matching over the class photos. Same steps as before the redesign.

    Returns (rows, logs, error). error is None or "no_students".
    """
    all_detected_ids = {}

    for idx, img in enumerate(images):
        img_np = np.array(img.convert('RGB'))
        detected, _, _ = predict_attendance(img_np)

        if detected:
            for sid in detected.keys():
                student_id = int(sid)
                all_detected_ids.setdefault(student_id, []).append(f"Photo {idx+1}")

    enrolled_students = _enrolled_students(subject_id)
    if not enrolled_students:
        return [], [], "no_students"

    rows, attendance_to_log = [], []
    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    for node in enrolled_students:
        student = node['students']
        sources = all_detected_ids.get(int(student['student_id']), [])
        is_present = len(sources) > 0

        rows.append({
            "name": student['name'],
            "student_id": student['student_id'],
            "found_in": ", ".join(sources),
            "is_present": is_present,
        })
        attendance_to_log.append({
            'student_id': student['student_id'],
            'subject_id': subject_id,
            'timestamp': current_timestamp,
            'is_present': bool(is_present)
        })
    return rows, attendance_to_log, None


def detect_from_voice(audio_bytes, subject_id):
    """Voice matching over a class recording. Same steps as before the redesign.

    Returns (rows, logs, error). error is None, "no_students" or "no_voice_profiles".
    """
    enrolled_students = _enrolled_students(subject_id)
    if not enrolled_students:
        return [], [], "no_students"

    candidates_dict = {
        s['students']['student_id']: s['students']['voice_embedding']
        for s in enrolled_students if s['students'].get('voice_embedding')
    }
    if not candidates_dict:
        return [], [], "no_voice_profiles"

    detected_scores = process_bulk_audio(audio_bytes, candidates_dict)

    rows, attendance_to_log = [], []
    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    for node in enrolled_students:
        student = node['students']
        score = detected_scores.get(student['student_id'], 0.0)
        is_present = bool(score > 0)

        rows.append({
            "name": student['name'],
            "student_id": student['student_id'],
            "found_in": "Voice" if is_present else "",
            "is_present": is_present,
        })
        attendance_to_log.append({
            'student_id': student['student_id'],
            'subject_id': subject_id,
            'timestamp': current_timestamp,
            'is_present': bool(is_present)
        })
    return rows, attendance_to_log, None


def save_attendance(logs):
    try:
        create_attendance(logs)
        return True
    except Exception:
        return False


def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['teacher_id']
    try:
        with st.spinner("Loading your subjects…"):
            subjects = get_teacher_subjects(teacher_id)
    except Exception:
        state_box("Your subjects couldn’t be loaded", "Check your connection, then reload the page.")
        return
    take_attendance_view(subjects, detect_from_photos, detect_from_voice, save_attendance)


def create_subject_for_teacher(subject_code, name, section):
    teacher_id = st.session_state.teacher_data['teacher_id']
    try:
        create_subject(subject_code, name, section, teacher_id)
        return True
    except Exception:
        return False


def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data['teacher_id']
    try:
        with st.spinner("Loading your subjects…"):
            subjects = get_teacher_subjects(teacher_id)
    except Exception:
        state_box("Your subjects couldn’t be loaded", "Check your connection, then reload the page.")
        return
    subjects_view(subjects, create_subject_for_teacher)


def summarise_attendance(records):
    """One row per class taken: same grouping as before the redesign.

    Returns [{"ts_group", "subject", "subject_code", "present", "total"}], newest first.
    """
    if not records:
        return []

    data = []
    for r in records:
        ts = r.get('timestamp')
        data.append({
            "ts_group": ts.split(".")[0] if ts else None,
            "Subject": r['subjects']['name'],
            "Subject Code": r['subjects']['subject_code'],
            "is_present": bool(r.get('is_present', False))
        })

    df = pd.DataFrame(data)

    summary = (
        df.groupby(['ts_group', 'Subject', 'Subject Code'])
        .agg(
            Present_Count=('is_present', 'sum'),
            Total_Count=('is_present', 'count')
        ).reset_index()
        .sort_values(by='ts_group', ascending=False)
    )

    return [
        {
            "ts_group": row['ts_group'],
            "subject": row['Subject'],
            "subject_code": row['Subject Code'],
            "present": int(row['Present_Count']),
            "total": int(row['Total_Count']),
        }
        for _, row in summary.iterrows()
    ]


def teacher_tab_attendance_records():
    teacher_id = st.session_state.teacher_data['teacher_id']
    try:
        with st.spinner("Loading attendance records…"):
            sessions = summarise_attendance(get_attendance_for_teacher(teacher_id))
    except Exception:
        state_box("Attendance records couldn’t be loaded", "Check your connection, then reload the page.")
        return
    records_view(sessions)


def login_teacher(username, password):
    if not username or not password:
        return False
    
    teacher = teacher_login(username, password)

    if teacher:
        st.session_state.user_role ='teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True
    

    return False
def teacher_screen_login():
    teacher_sign_in_view(login_teacher)



def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "Fill in your name, a username and a password."
    if check_teacher_exists(teacher_username):
        return False, "That username is taken. Try another one."
    if teacher_pass != teacher_pass_confirm:
        return False, "The two passwords don’t match."
    
    try:
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Account created."
    except Exception as e:
        return False, "The account couldn’t be created. Check your connection and try again."
    

def teacher_screen_register():
    teacher_register_view(register_teacher)
