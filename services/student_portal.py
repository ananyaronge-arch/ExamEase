
import streamlit as st
import pandas as pd

from database.db import get_connection
from services.student_auth import (
    request_student_otp,
    verify_student_otp,
    development_mode
)

def clear_pending_login():
    for key in [
        "student_pending_id",
        "student_pending_name",
        "student_pending_mobile",
        "student_pending_prn",
        "student_dev_otp"
    ]:
        st.session_state.pop(key, None)

def student_logout():
    st.session_state["student_portal_id"] = None
    clear_pending_login()
    st.session_state["portal_mode"] = None
    st.rerun()


def render_student_portal():

    st.markdown("""
    <style>
    .student-header {
        background: linear-gradient(120deg, #172554, #4338CA);
        padding: 28px;
        border-radius: 18px;
        color: white;
        margin-bottom: 24px;
    }
    .student-header h1 {
        color: white;
        margin-bottom: 5px;
    }
    .student-header p {
        color: #DBEAFE;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="student-header">
        <h1>🎓 ExamEase Student Portal</h1>
        <p>Your examination information, seating arrangement
        and notifications in one place.</p>
    </div>
    """, unsafe_allow_html=True)

    # -----------------------------------------------
    # STUDENT LOGIN
    # -----------------------------------------------

    student_id = st.session_state.get("student_portal_id")

    if not student_id:

        pending_id = st.session_state.get("student_pending_id")

        # ---------------------------------------
        # PRN LOGIN
        # ---------------------------------------

        if not pending_id:

            st.subheader("Student Login")
            st.caption("Enter your university PRN to begin verification.")

            with st.form("student_prn_form"):

                prn = st.text_input(
                    "University PRN",
                    placeholder="Enter your registered PRN"
                )

                submitted = st.form_submit_button(
                    "Continue",
                    use_container_width=True
                )

            if submitted:

                result = request_student_otp(prn)

                if result["success"]:

                    st.session_state["student_pending_id"] = result["student_id"]
                    st.session_state["student_pending_prn"] = prn.strip().upper()
                    st.session_state["student_pending_name"] = result["student_name"]
                    st.session_state["student_dev_otp"] = result.get("development_otp")

                    st.rerun()

                else:
                    st.error(result["message"])

        # ---------------------------------------
        # OTP VERIFICATION
        # ---------------------------------------

        else:

            st.subheader("Verify Your Identity")

            st.write(
                f"Hello, **{st.session_state['student_pending_name']}**!"
            )

            st.caption("Enter the six-digit demo OTP shown below.")

            if development_mode():

                st.warning(
                    "DEVELOPMENT MODE: This is a test OTP. "
                    "No SMS has been sent."
                )

                st.code(
                    st.session_state.get("student_dev_otp", ""),
                    language=None
                )

            with st.form("student_otp_form"):

                otp = st.text_input(
                    "Enter six-digit OTP",
                    max_chars=6,
                    placeholder="000000"
                )

                verify_clicked = st.form_submit_button(
                    "Verify & Login",
                    use_container_width=True
                )

            if verify_clicked:

                success, message = verify_student_otp(
                    pending_id,
                    otp
                )

                if success:

                    st.session_state["student_portal_id"] = pending_id
                    clear_pending_login()

                    st.success(message)
                    st.rerun()

                else:
                    st.error(message)

            if st.button("Request a new OTP"):

                result = request_student_otp(
                    st.session_state["student_pending_prn"]
                )

                if result["success"]:

                    st.session_state["student_dev_otp"] = (
                        result.get("development_otp")
                    )

                    st.success("New OTP generated successfully!")
                    st.rerun()

                else:
                    st.error(result["message"])

            if st.button("Back to Student Login"):
                clear_pending_login()
                st.rerun()

        # ---------------------------------------
        # BACK TO PORTAL SELECTION
        # ---------------------------------------

        if st.button("Back to Portal Selection"):
            clear_pending_login()
            st.session_state["portal_mode"] = None
            st.rerun()

        return


    # -----------------------------------------------
    # LOAD STUDENT PROFILE
    # -----------------------------------------------

    connection = get_connection()

    try:

        student = connection.execute(
            """
            SELECT id, prn, name, branch, semester,
                   registered_contact
            FROM students
            WHERE id = ? AND is_active = 1
            """,
            (student_id,)
        ).fetchone()

        if not student:
            student_logout()
            return

        # Only published examinations are visible.
        exams = connection.execute(
            """
            SELECT name, subject_name, subject_code,
                   exam_date, start_time, end_time, status
            FROM examinations
            WHERE status = 'published'
              AND (
                    branch IS NULL OR TRIM(branch) = ''
                    OR LOWER(TRIM(branch)) = LOWER(TRIM(?))
                  )
              AND (
                    semester IS NULL OR semester = ?
                  )
            ORDER BY exam_date, start_time
            """,
            (student["branch"], student["semester"])
        ).fetchall()

        # Only approved AND published seating is visible.
        seating = connection.execute(
            """
            SELECT
                e.name AS examination,
                e.subject_name,
                e.subject_code,
                e.exam_date,
                e.start_time,
                e.end_time,
                r.room_name,
                sr.seat_number,
                sv.version,
                sp.published_at
            FROM seating_records sr
            JOIN examinations e
                ON e.id = sr.examination_id
            JOIN rooms r
                ON r.id = sr.room_id
            JOIN seating_versions sv
                ON sv.examination_id = sr.examination_id
               AND sv.version = sr.version
            JOIN seating_publications sp
                ON sp.seating_version_id = sv.id
            WHERE sr.student_id = ?
              AND sv.status = 'Approved'
              AND sp.status = 'Published'
            ORDER BY e.exam_date
            """,
            (student_id,)
        ).fetchall()

        notifications = connection.execute(
            """
            SELECT id, message, is_read, created_at
            FROM notifications
            WHERE student_id = ?
            ORDER BY created_at DESC
            """,
            (student_id,)
        ).fetchall()

    finally:
        connection.close()

    # -----------------------------------------------
    # STUDENT DASHBOARD
    # -----------------------------------------------

    # STUDENT WELCOME HEADER
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(120deg, #172554, #2563eb);
            padding: 28px;
            border-radius: 16px;
            color: white;
            margin-bottom: 20px;
        ">
            <div style="font-size: 14px; opacity: 0.85;">
                EXAMEASE STUDENT PORTAL
            </div>
            <h2 style="color: white; margin: 8px 0;">
                Welcome, {student['name']} 👋
            </h2>
            <div style="font-size: 14px;">
                {student['prn']} &nbsp; | &nbsp;
                {student['branch']} &nbsp; | &nbsp;
                Semester {student['semester']}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # DASHBOARD METRICS
    unread_count = sum(
        1 for n in notifications if not n["is_read"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("📚 Examinations", len(exams))
    col2.metric("🪑 Published Seats", len(seating))
    col3.metric("🔔 Unread Notifications", unread_count)

        # -----------------------------------------------
    # EXAMINATION TIMETABLE
    # -----------------------------------------------

    st.subheader("📅 Examination Timetable")

    if exams:
        for exam in exams:
            with st.container(border=True):
                st.markdown(f"**{exam['name']}**")

                st.caption(
                    f"{exam['subject_name']} | "
                    f"{exam['subject_code'] or 'No subject code'}"
                )

                col1, col2, col3 = st.columns(3)

                col1.markdown("**Date**")
                col1.write(exam["exam_date"])

                col2.markdown("**Start Time**")
                col2.write(exam["start_time"])

                col3.markdown("**End Time**")
                col3.write(exam["end_time"] or "-")
    else:
        st.info("No published examinations are available yet.")

        # -----------------------------------------------
    # SEATING ARRANGEMENT
    # -----------------------------------------------

    st.subheader("🪑 My Published Seating Arrangements")

    if seating:

        seating_df = pd.DataFrame([
            {
                "Examination": s["examination"],
                "Subject": s["subject_name"],
                "Date": s["exam_date"],
                "Time": s["start_time"],
                "Room": s["room_name"],
                "Seat Number": s["seat_number"],
                "Version": s["version"]
            }
            for s in seating
        ])


        for s in seating:
            with st.container(border=True):
                st.markdown(f"### {s['subject_name']}")
                st.caption(s["examination"])

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("🏫 Room", s["room_name"])

                with col2:
                    st.metric("🪑 Your Seat", s["seat_number"])

                with col3:
                    st.metric("📋 Version", s["version"])

                st.caption(
                    f"📅 {s['exam_date']}  |  "
                    f"🕘 {s['start_time']}"
                )



        st.download_button(
            "Download My Seating Details",
            data=seating_df.to_csv(index=False).encode("utf-8"),
            file_name="ExamEase_My_Seating.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info(
            "Your approved seating arrangement will appear here "
            "after it has been published by the university."
        )


    st.divider()

    # -----------------------------------------------
    # NOTIFICATIONS
    # -----------------------------------------------

    st.subheader("🔔 My Notifications")

    if notifications:

        for notification in notifications:

            with st.container(border=True):

                status = (
                    "🟢 New"
                    if not notification["is_read"]
                    else "✓ Read"
                )

                st.caption(
                    f"{status} | {notification['created_at']}"
                )

                st.write(notification["message"])

        if any(not n["is_read"] for n in notifications):

            if st.button("Mark All Notifications as Read"):

                connection = get_connection()

                try:
                    connection.execute(
                        """
                        UPDATE notifications
                        SET is_read = 1
                        WHERE student_id = ?
                        """,
                        (student_id,)
                    )

                    connection.commit()

                finally:
                    connection.close()

                st.rerun()

    else:
        st.info("You don't have any notifications yet.")

    st.divider()

    if st.button("Logout from Student Portal"):
        student_logout()
