import io
import streamlit as st
import pandas as pd

from database.db import get_connection, initialize_database
from database.demo_seed import seed_demo_database
from database.migrate_approval import migrate as migrate_approval
from database.migrate_publications import migrate as migrate_publications
from services.student_import import import_students
from services.admin_auth import create_admin, authenticate_admin
from services.seating_approval import approve_seating, reject_seating
from services.seating_publication import schedule_publication, publish_due_seatings
from services.student_auth import (
    request_student_otp,
    verify_student_otp
)
from services.student_portal import render_student_portal

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ExamEase | University Admin",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# DATABASE INITIALIZATION
# =====================================================
@st.cache_resource
def setup_database():
    initialize_database()
    migrate_approval()
    migrate_publications()

    try:
        demo_mode = (
            str(st.secrets["EXAMEASE_DEMO_MODE"]).lower() == "true"
        )
    except Exception:
        demo_mode = False

    if demo_mode:
        seed_demo_database()

setup_database()
# =====================================================
# PREMIUM INTERACTIVE DESIGN SYSTEM
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* GLOBAL */

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #F4F7FC;
    color: #17243D;
}

/* MAIN CONTENT */

.main .block-container {
    padding: 2rem 2.5rem;
    max-width: 1500px;
}

/* HEADINGS */

h1, h2, h3, h4, h5, h6 {
    color: #14264B !important;
    font-weight: 750 !important;
}

h1 {
    font-size: 2.1rem !important;
}

p, li {
    color: #34425C !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #101B38 0%,
        #192D58 100%
    );
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px;
    padding: 8px 10px;
    transition: background 0.18s ease, transform 0.15s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #304777;
    transform: translateX(3px);
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DFE6F2;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(20, 38, 75, 0.06);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 26px rgba(49, 91, 214, 0.12);
    border-color: #9BB3EA;
}

[data-testid="stMetricLabel"] {
    color: #52617A !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #315BD6 !important;
    font-weight: 800;
}

/* BORDERED CONTAINERS (INTERACTIVE CARDS) */

[data-testid="stVerticalBlockBorderWrapper"] {
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    border-radius: 16px !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 8px 22px rgba(20, 38, 75, 0.08);
    border-color: #A8BCEB !important;
}

/* INPUT FIELDS */

.stTextInput label,
.stSelectbox label,
.stFileUploader label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stTimeInput label {
    color: #17243D !important;
    font-weight: 650 !important;
}

.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background: #FFFFFF !important;
    color: #17243D !important;
    border: 1px solid #C9D4E5 !important;
    border-radius: 9px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: #315BD6 !important;
    box-shadow: 0 0 0 3px rgba(49, 91, 214, 0.15) !important;
}

[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    color: #17243D !important;
    border-color: #C9D4E5 !important;
    border-radius: 9px !important;
}

input::placeholder,
textarea::placeholder {
    color: #718096 !important;
    opacity: 1 !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        100deg,
        #315BD6,
        #6548D8
    ) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 650 !important;
    min-height: 42px;
    transition: transform 0.14s ease, box-shadow 0.18s ease, filter 0.15s ease !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(100deg, #2448B8, #5538C8) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(49, 91, 214, 0.25) !important;
}

.stButton > button:active {
    transform: translateY(0px);
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    color: #34425C !important;
    font-weight: 650 !important;
    background: #E9EFF9;
    border-radius: 10px 10px 0 0;
    padding: 8px 18px;
    transition: background 0.15s ease;
}

.stTabs [aria-selected="true"] {
    color: #FFFFFF !important;
    background: #315BD6 !important;
}

/* TABLES & EXPANDERS */

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #DFE6F2;
    border-radius: 12px;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #DFE6F2 !important;
    border-radius: 12px !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 2px dashed #8DA5DF;
    border-radius: 13px;
    padding: 15px;
    transition: border-color 0.2s ease, background 0.2s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #315BD6;
    background: #F8FAFF;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* DIVIDERS */

hr {
    border-color: #DFE6F2 !important;
}

/* CUSTOM BRAND HEADER & BANNER */

.brand-title {
    font-size: 25px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 0.5px;
}

.brand-subtitle {
    color: #C6D4F5;
    font-size: 11px;
    letter-spacing: 1.5px;
    font-weight: 600;
}

.hero-banner {
    background: linear-gradient(115deg, #101B38 0%, #2448B8 60%, #6548D8 100%);
    color: #FFFFFF !important;
    padding: 24px 28px;
    border-radius: 18px;
    margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(20, 38, 75, 0.16);
}

.hero-banner h1, .hero-banner p {
    color: #FFFFFF !important;
    margin: 0;
}

.hero-banner p {
    color: #DCE6FF !important;
    margin-top: 6px;
    font-size: 15px;
}

.step-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin: 12px 0 18px 0;
}

.step-chip {
    background: #FFFFFF;
    border: 1px solid #DFE6F2;
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 600;
    color: #34425C;
}

.step-chip-done {
    background: #E8F8F0;
    border-color: #9CE0BE;
    color: #146C43;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE FUNCTIONS (LOGIC UNCHANGED)
# =====================================================

def get_dashboard_data():

    connection = get_connection()

    students = connection.execute(
        "SELECT COUNT(*) FROM students WHERE is_active = 1"
    ).fetchone()[0]

    exams = connection.execute(
        "SELECT COUNT(*) FROM examinations"
    ).fetchone()[0]

    rooms = connection.execute(
        "SELECT COUNT(*) FROM rooms"
    ).fetchone()[0]

    allocated = connection.execute(
        "SELECT COUNT(*) FROM seating_records"
    ).fetchone()[0]

    connection.close()

    return students, exams, rooms, allocated


def add_student(prn, name, branch, semester, contact):

    connection = get_connection()

    try:

        connection.execute("""
            INSERT INTO students
            (prn, name, branch, semester, registered_contact)
            VALUES (?, ?, ?, ?, ?)
        """, (
            prn,
            name,
            branch,
            semester,
            contact
        ))

        connection.commit()

        return True, "Student registered successfully!"

    except Exception as error:

        if "UNIQUE constraint failed" in str(error):
            return False, "This PRN is already registered."

        return False, f"Registration failed: {error}"

    finally:
        connection.close()


# ============================================================
# ADMIN AUTHENTICATION
# ============================================================

def get_admin_count():
    connection = get_connection()
    try:
        result = connection.execute(
            "SELECT COUNT(*) AS total FROM admins"
        ).fetchone()
        return result["total"]
    finally:
        connection.close()


def navigate_to(target_page):
    st.session_state["nav_page"] = target_page


if "admin_user" not in st.session_state:
    st.session_state["admin_user"] = None

if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Dashboard"

# -----------------------------------------------
# PORTAL SELECTION
# -----------------------------------------------

if "portal_mode" not in st.session_state:
    st.session_state["portal_mode"] = None

if st.session_state["portal_mode"] is None:

    st.markdown("""
    <div class="hero-banner" style="text-align:center; padding:34px 20px;">
        <h1 style="font-size:2.4rem !important;">🎓 Welcome to ExamEase</h1>
        <p style="font-size:17px;">
            Your University Examination Management System — Select your portal to continue
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.subheader("🛡️ Administrator Portal")
            st.write(
                "Manage students, examinations, rooms, "
                "seating arrangements and publications."
            )
            st.caption("• Bulk Student Import  • PDF Seating Validation  • Scheduled Publishing")

            if st.button(
                "Enter Administrator Portal →",
                use_container_width=True
            ):
                st.session_state["portal_mode"] = "admin"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.subheader("🎓 Student Portal")
            st.write(
                "View your examination timetable, "
                "published seating and notifications."
            )
            st.caption("• OTP Login  • Live Seating Lookup  • Exam Timetable")

            if st.button(
                "Enter Student Portal →",
                use_container_width=True
            ):
                st.session_state["portal_mode"] = "student"
                st.rerun()

    st.stop()


# -----------------------------------------------
# STUDENT PORTAL ROUTING
# -----------------------------------------------

if st.session_state["portal_mode"] == "student":

    if st.sidebar.button("⇄ Switch Portal", use_container_width=True):
        st.session_state["portal_mode"] = None
        st.rerun()

    render_student_portal()
    st.stop()

admin_count = get_admin_count()

if st.session_state["admin_user"] is None:

    if st.button("← Back to Portal Selection"):
        st.session_state["portal_mode"] = None
        st.rerun()

    st.markdown(
        """
        <div class="hero-banner" style="text-align:center; padding:26px 18px;">
            <h1>🎓 ExamEase Administration</h1>
            <p>University Examination Management System</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        with st.container(border=True):
            if admin_count == 0:

                st.markdown("### Set up your administrator account")
                st.info("Create the first administrator account to secure ExamEase.")

                with st.form("admin_setup_form"):
                    username = st.text_input("Administrator Username", placeholder="Choose a username")
                    password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="Enter strong password"
                    )
                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter password"
                    )

                    setup_submitted = st.form_submit_button(
                        "Create Administrator Account",
                        use_container_width=True
                    )

                if setup_submitted:
                    if password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        success, message = create_admin(username, password)

                        if success:
                            st.success(message)
                            st.session_state["admin_user"] = (
                                authenticate_admin(username, password)
                            )
                            st.rerun()
                        else:
                            st.error(message)

            else:

                st.markdown("### Administrator Login")
                st.caption("Sign in to access the ExamEase administration dashboard.")

                with st.form("admin_login_form"):
                    username = st.text_input("Username", placeholder="Enter admin username")
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter password"
                    )

                    login_submitted = st.form_submit_button(
                        "Sign In →",
                        use_container_width=True
                    )

                if login_submitted:
                    admin = authenticate_admin(username, password)

                    if admin:
                        st.session_state["admin_user"] = admin
                        st.toast(f"Welcome back, {admin['username']}!", icon="🎓")
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

    st.stop()


# ============================================================
# AUTHENTICATED ADMIN SESSION
# ============================================================

NAV_ITEMS = {
    "Dashboard": "📊 Dashboard",
    "Student Management": "👨‍🎓 Student Management",
    "Exam Management": "📝 Exam Management",
    "Room Management": "🏫 Room Management",
    "Upload Seating Arrangement": "📄 Upload Seating Arrangement",
    "Seating Version History": "🕒 Seating Version History",
    "Seat Validation": "🔍 Seat Validation",
    "Publish Seating": "🚀 Publish Seating",
}

st.sidebar.markdown("""
<div class="brand-title">🎓 ExamEase</div>
<div class="brand-subtitle">UNIVERSITY EXAMINATION SYSTEM</div>
""", unsafe_allow_html=True)

st.sidebar.write("")
st.sidebar.success(
    f"Signed in: {st.session_state['admin_user']['username']}"
)

side_col1, side_col2 = st.sidebar.columns(2)
with side_col1:
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state["admin_user"] = None
        st.rerun()
with side_col2:
    if st.button("⇄ Portal", use_container_width=True):
        st.session_state["admin_user"] = None
        st.session_state["portal_mode"] = None
        st.rerun()

st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN NAVIGATION",
    list(NAV_ITEMS.keys()),
    format_func=lambda key: NAV_ITEMS[key],
    key="nav_page"
)

st.sidebar.divider()
st.sidebar.caption("Examination Management Platform")
st.sidebar.caption("Version 1.0")


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    students, exams, rooms, allocated = get_dashboard_data()

    st.markdown(f"""
    <div class="hero-banner">
        <h1>Welcome to ExamEase, {st.session_state['admin_user']['username']} 👋</h1>
        <p>Your interactive university examination workspace — monitor records and jump directly into any module.</p>
    </div>
    """, unsafe_allow_html=True)

    # Interactive Workflow Readiness Strip
    s_cls = "step-chip-done" if students > 0 else ""
    e_cls = "step-chip-done" if exams > 0 else ""
    r_cls = "step-chip-done" if rooms > 0 else ""
    a_cls = "step-chip-done" if allocated > 0 else ""

    st.markdown(f"""
    <div class="step-strip">
        <span class="step-chip {s_cls}">{'✅' if students > 0 else '⏳'} 1. Students ({students})</span>
        <span class="step-chip {e_cls}">{'✅' if exams > 0 else '⏳'} 2. Examinations ({exams})</span>
        <span class="step-chip {r_cls}">{'✅' if rooms > 0 else '⏳'} 3. Rooms ({rooms})</span>
        <span class="step-chip {a_cls}">{'✅' if allocated > 0 else '⏳'} 4. Seating Allocated ({allocated})</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("👨‍🎓 Registered Students", students)
    col2.metric("📝 Examinations", exams)
    col3.metric("🏫 Examination Rooms", rooms)
    col4.metric("💺 Allocated Seats", allocated)

    st.write("")
    st.subheader("Quick-Launch Modules")

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(border=True):
            st.markdown("### 👨‍🎓 Student Management")
            st.write(
                "Register students, search by PRN or branch, "
                "and bulk-import CSV/Excel rosters."
            )
            st.button(
                "Open Student Management →",
                key="dash_btn_students",
                use_container_width=True,
                on_click=navigate_to,
                args=("Student Management",)
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 📝 Examination Management")
            st.write(
                "Create examination schedules, set release times, "
                "and publish draft examinations."
            )
            st.button(
                "Open Exam Management →",
                key="dash_btn_exams",
                use_container_width=True,
                on_click=navigate_to,
                args=("Exam Management",)
            )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(border=True):
            st.markdown("### 🏫 Room Management")
            st.write(
                "Maintain examination rooms, visualize capacity, "
                "and update room details."
            )
            st.button(
                "Open Room Management →",
                key="dash_btn_rooms",
                use_container_width=True,
                on_click=navigate_to,
                args=("Room Management",)
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 💺 Seating & Publication")
            st.write(
                "Upload seating PDFs, inspect validation errors, "
                "approve versions, and schedule release."
            )
            sub_c1, sub_c2 = st.columns(2)
            with sub_c1:
                st.button(
                    "Upload PDF →",
                    key="dash_btn_upload",
                    use_container_width=True,
                    on_click=navigate_to,
                    args=("Upload Seating Arrangement",)
                )
            with sub_c2:
                st.button(
                    "Publish →",
                    key="dash_btn_publish",
                    use_container_width=True,
                    on_click=navigate_to,
                    args=("Publish Seating",)
                )


# =====================================================
# STUDENT MANAGEMENT
# =====================================================

elif page == "Student Management":

    st.title("Student Management 👨‍🎓")
    st.caption("Register, import, filter, and manage student records.")

    tab1, tab2, tab3 = st.tabs([
        "➕ Register Student",
        "📋 View Students",
        "📤 Bulk Import"
    ])

    # -------------------------------------------------
    # REGISTER STUDENT
    # -------------------------------------------------

    with tab1:

        st.subheader("Register a New Student")

        with st.form("student_registration"):

            reg_c1, reg_c2 = st.columns(2)

            with reg_c1:
                prn = st.text_input(
                    "PRN Number *",
                    placeholder="Enter university PRN"
                )
                branch = st.selectbox(
                    "Branch *",
                    [
                        "Computer Engineering",
                        "Artificial Intelligence and Machine Learning",
                        "Information Technology",
                        "Electronics and Telecommunication",
                        "Mechanical Engineering",
                        "Civil Engineering",
                        "Electrical Engineering",
                        "Other"
                    ]
                )
                contact = st.text_input(
                    "Registered Contact Number (Optional)",
                    placeholder="10-digit mobile number"
                )

            with reg_c2:
                name = st.text_input(
                    "Full Name *",
                    placeholder="Enter student's full name"
                )
                semester = st.selectbox(
                    "Semester *",
                    [1, 2, 3, 4, 5, 6, 7, 8]
                )

            submitted = st.form_submit_button(
                "Register Student →",
                use_container_width=True
            )

            if submitted:

                if not prn.strip() or not name.strip():
                    st.error("PRN and student name are required.")

                elif contact.strip() and not contact.strip().isdigit():
                    st.error("Contact number must contain digits only.")

                elif contact.strip() and len(contact.strip()) != 10:
                    st.error("Enter a valid 10-digit contact number.")

                else:
                    success, message = add_student(
                        prn.strip().upper(),
                        name.strip(),
                        branch,
                        semester,
                        contact.strip() or None
                    )

                    if success:
                        st.success(message)
                        st.toast("Student added!", icon="✅")
                    else:
                        st.error(message)

    # -------------------------------------------------
    # VIEW STUDENTS
    # -------------------------------------------------

    with tab2:

        st.subheader("Registered Students")

        flt1, flt2, flt3 = st.columns([2, 1.5, 1])

        with flt1:
            search = st.text_input(
                "🔍 Search by PRN or student name",
                placeholder="Enter PRN or name..."
            )

        connection = get_connection()

        if search.strip():
            student_records = connection.execute("""
                SELECT prn, name, branch, semester,
                       registered_contact, is_active
                FROM students
                WHERE prn LIKE ? OR name LIKE ?
                ORDER BY name
            """, (
                f"%{search.strip()}%",
                f"%{search.strip()}%"
            )).fetchall()
        else:
            student_records = connection.execute("""
                SELECT prn, name, branch, semester,
                       registered_contact, is_active
                FROM students
                ORDER BY name
            """).fetchall()

        connection.close()

        if student_records:

            student_df = pd.DataFrame([
                {
                    "PRN": s["prn"],
                    "Name": s["name"],
                    "Branch": s["branch"],
                    "Semester": s["semester"],
                    "Contact": s["registered_contact"] or "-",
                    "Status": "Active" if s["is_active"] else "Inactive"
                }
                for s in student_records
            ])

            with flt2:
                branch_filter = st.selectbox(
                    "Filter Branch",
                    ["All Branches"] + sorted(student_df["Branch"].unique().tolist())
                )
            with flt3:
                sem_filter = st.selectbox(
                    "Filter Semester",
                    ["All"] + sorted(student_df["Semester"].unique().tolist())
                )

            if branch_filter != "All Branches":
                student_df = student_df[student_df["Branch"] == branch_filter]
            if sem_filter != "All":
                student_df = student_df[student_df["Semester"] == sem_filter]

            m1, m2 = st.columns(2)
            m1.metric("Matching Students", len(student_df))
            m2.metric("Branches Represented", student_df["Branch"].nunique() if not student_df.empty else 0)

            st.dataframe(
                student_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No student records found.")

    # -------------------------------------------------
    # BULK STUDENT IMPORT
    # -------------------------------------------------

    with tab3:

        st.subheader("Bulk Student Import 📤")
        st.write("Upload a CSV or Excel file to register multiple students at once.")

        with st.container(border=True):
            st.markdown("#### Step 1 — Download the sample template")

            template = pd.DataFrame({
                "PRN": ["2026001", "2026002"],
                "Name": ["Rahul Sharma", "Priya Patil"],
                "Branch": [
                    "Computer Engineering",
                    "Artificial Intelligence and Machine Learning"
                ],
                "Semester": [5, 5],
                "Contact": ["9876543210", "9876543211"]
            })

            st.download_button(
                "⬇️ Download Student CSV Template",
                data=template.to_csv(index=False).encode("utf-8"),
                file_name="ExamEase_Student_Template.csv",
                mime="text/csv"
            )
            st.caption("Required columns: PRN, Name, Branch, Semester. Contact is optional.")

        st.write("")

        with st.container(border=True):
            st.markdown("#### Step 2 — Upload & Preview student records")

            uploaded_file = st.file_uploader(
                "Choose your student data file",
                type=["csv", "xlsx", "xlsm"],
                key="student_bulk_upload"
            )

            if uploaded_file:

                st.success(f"Selected file: {uploaded_file.name}")

                # Safe non-destructive preview using a byte copy
                try:
                    file_bytes_copy = io.BytesIO(uploaded_file.getvalue())
                    if uploaded_file.name.lower().endswith(".csv"):
                        preview_df = pd.read_csv(file_bytes_copy)
                    else:
                        preview_df = pd.read_excel(file_bytes_copy)
                    with st.expander(f"👁️ Preview Uploaded File ({len(preview_df)} rows detected)", expanded=True):
                        st.dataframe(preview_df.head(5), use_container_width=True, hide_index=True)
                except Exception:
                    pass

                st.info("Existing PRNs and duplicate PRNs in the uploaded file will be rejected.")

                if st.button("🚀 Import Student Records", use_container_width=True):

                    try:
                        with st.spinner("Importing student records..."):
                            result = import_students(
                                uploaded_file.getvalue(),
                                uploaded_file.name
                            )

                        st.divider()
                        st.subheader("Student Import Report")

                        col1, col2 = st.columns(2)
                        col1.metric("Successfully Imported", result["success"])
                        col2.metric("Failed Records", result["failed"])

                        if result["success"] > 0:
                            st.success(f"{result['success']} students imported successfully!")
                            st.toast(f"Imported {result['success']} students!", icon="🚀")

                        if result["failed"] > 0:
                            st.warning(f"{result['failed']} records could not be imported.")

                        if result["errors"]:
                            with st.expander("View Import Errors"):
                                for error in result["errors"]:
                                    st.write("• " + error)

                        if result["failed"] == 0:
                            st.success("All uploaded student records were processed successfully.")

                    except Exception as error:
                        st.error(f"Import could not be completed: {error}")


# =====================================================
# EXAM MANAGEMENT
# =====================================================

elif page == "Exam Management":

    st.title("Examination Management 📝")
    st.caption("Create, schedule, filter, and manage university examinations.")

    tab1, tab2 = st.tabs([
        "➕ Create Examination",
        "📋 View Examinations"
    ])

    # -------------------------------------------------
    # CREATE EXAMINATION
    # -------------------------------------------------

    with tab1:

        st.subheader("Create New Examination")

        with st.form("create_examination_form"):

            st.markdown("#### Academic Information")

            col1, col2 = st.columns(2)

            with col1:
                exam_name = st.text_input(
                    "Examination Name *",
                    placeholder="e.g. Winter Semester Examination 2026"
                )
                academic_year = st.text_input(
                    "Academic Year",
                    placeholder="e.g. 2026-27"
                )
                semester = st.selectbox(
                    "Semester *",
                    [1, 2, 3, 4, 5, 6, 7, 8]
                )

            with col2:
                branch = st.text_input(
                    "Branch *",
                    placeholder="e.g. Artificial Intelligence and ML"
                )
                subject_name = st.text_input(
                    "Subject Name *",
                    placeholder="e.g. Database Management Systems"
                )
                subject_code = st.text_input(
                    "Subject Code",
                    placeholder="e.g. AIML301"
                )

            st.divider()
            st.markdown("#### Examination Schedule")

            col3, col4 = st.columns(2)

            with col3:
                exam_date = st.date_input("Examination Date *")
                start_time = st.time_input("Start Time *")

            with col4:
                end_time = st.time_input("End Time *")
                release_time = st.time_input(
                    "Seating Release Time",
                    value=pd.Timestamp("09:30").time()
                )

            st.caption("Set the seating release time according to your university's examination schedule.")

            submitted = st.form_submit_button(
                "Save Examination →",
                use_container_width=True
            )

            if submitted:

                if not all([exam_name.strip(), branch.strip(), subject_name.strip()]):
                    st.error("Please fill in all required fields.")

                elif end_time <= start_time:
                    st.error("End time must be later than start time.")

                else:

                    connection = get_connection()

                    try:
                        connection.execute(
                            """
                            INSERT INTO examinations (
                                name, academic_year, semester, branch,
                                subject_name, subject_code, exam_date,
                                start_time, end_time, release_time, status
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                exam_name.strip(),
                                academic_year.strip(),
                                semester,
                                branch.strip(),
                                subject_name.strip(),
                                subject_code.strip(),
                                exam_date.isoformat(),
                                start_time.strftime("%H:%M"),
                                end_time.strftime("%H:%M"),
                                release_time.strftime("%H:%M"),
                                "draft"
                            )
                        )
                        connection.commit()
                        st.toast("Examination created!", icon="📝")
                        st.success("Examination created successfully!")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to save examination: {error}")

                    finally:
                        connection.close()

    # -------------------------------------------------
    # VIEW EXAMINATIONS
    # -------------------------------------------------

    with tab2:

        st.subheader("Examination Records")

        connection = get_connection()

        examinations = pd.read_sql_query(
            """
            SELECT
                id,
                name AS 'Examination',
                academic_year AS 'Academic Year',
                semester AS 'Semester',
                branch AS 'Branch',
                subject_name AS 'Subject',
                subject_code AS 'Subject Code',
                exam_date AS 'Date',
                start_time AS 'Start Time',
                end_time AS 'End Time',
                release_time AS 'Release Time',
                status AS 'Status'
            FROM examinations
            ORDER BY exam_date DESC, start_time DESC
            """,
            connection
        )

        connection.close()

        if examinations.empty:

            st.info("No examinations have been created yet.")

        else:

            draft_count = int((examinations["Status"].astype(str).str.lower() == "draft").sum())
            pub_count = int((examinations["Status"].astype(str).str.lower() == "published").sum())

            mc1, mc2, mc3 = st.columns(3)
            mc1.metric("Total Examinations", len(examinations))
            mc2.metric("Drafts", draft_count)
            mc3.metric("Published", pub_count)

            ef1, ef2, ef3 = st.columns([2, 1, 1])
            with ef1:
                exam_search = st.text_input("🔍 Search Examination / Subject / Code", placeholder="Type to filter...")
            with ef2:
                exam_status_flt = st.selectbox("Status", ["All", "draft", "published"])
            with ef3:
                exam_branch_flt = st.selectbox(
                    "Branch",
                    ["All"] + sorted(examinations["Branch"].dropna().unique().tolist())
                )

            filtered_exams = examinations.copy()
            if exam_status_flt != "All":
                filtered_exams = filtered_exams[filtered_exams["Status"].astype(str).str.lower() == exam_status_flt]
            if exam_branch_flt != "All":
                filtered_exams = filtered_exams[filtered_exams["Branch"] == exam_branch_flt]
            if exam_search.strip():
                q = exam_search.strip()
                mask = filtered_exams[["Examination", "Subject", "Subject Code"]].fillna("").astype(str).apply(
                    lambda c: c.str.contains(q, case=False, regex=False)
                ).any(axis=1)
                filtered_exams = filtered_exams[mask]

            st.dataframe(
                filtered_exams,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            act_c1, act_c2 = st.columns(2, gap="large")

            # ---------------------------------------------
            # PUBLISH DRAFT EXAMINATION
            # ---------------------------------------------

            with act_c1:
                with st.container(border=True):
                    st.markdown("#### 🚀 Publish Draft Examination")

                    publishable_exams = examinations[
                        examinations["Status"].astype(str).str.lower() == "draft"
                    ]

                    if not publishable_exams.empty:

                        publish_options = {
                            f"{row['Examination']} - {row['Subject']} ({row['Date']}) | ID: {row['id']}":
                            int(row["id"])
                            for _, row in publishable_exams.iterrows()
                        }

                        with st.form("publish_exam_form"):

                            selected_publish_label = st.selectbox(
                                "Select examination to publish",
                                list(publish_options.keys())
                            )

                            confirm_publish = st.checkbox(
                                "I confirm this examination is ready to be published."
                            )

                            publish_submitted = st.form_submit_button(
                                "Publish Examination",
                                type="primary",
                                use_container_width=True
                            )

                        if publish_submitted:

                            if not confirm_publish:
                                st.warning("Please confirm the examination before publishing.")
                            else:
                                publish_exam_id = publish_options[selected_publish_label]
                                connection = get_connection()
                                try:
                                    cursor = connection.execute(
                                        """
                                        UPDATE examinations
                                        SET status = 'published'
                                        WHERE id = ?
                                        AND LOWER(status) = 'draft'
                                        """,
                                        (publish_exam_id,)
                                    )
                                    connection.commit()

                                    if cursor.rowcount == 1:
                                        st.toast("Examination published!", icon="🚀")
                                        st.success(
                                            "Examination published successfully! "
                                            "It is now eligible to appear in the student examination portal."
                                        )
                                        st.rerun()
                                    else:
                                        st.warning("The examination was not published. Its status may have changed.")

                                except Exception as error:
                                    connection.rollback()
                                    st.error(f"Publication failed: {error}")

                                finally:
                                    connection.close()
                    else:
                        st.info("There are no draft examinations available to publish.")

            # ---------------------------------------------
            # DELETE DRAFT EXAMINATION
            # ---------------------------------------------

            with act_c2:
                with st.container(border=True):
                    st.markdown("#### 🗑️ Delete Draft Examination")

                    draft_exams = examinations[examinations["Status"] == "draft"]

                    if not draft_exams.empty:

                        exam_options = {
                            f"{row['Examination']} - {row['Subject']} ({row['Date']})": row["id"]
                            for _, row in draft_exams.iterrows()
                        }

                        selected_exam = st.selectbox(
                            "Select a draft examination",
                            list(exam_options.keys())
                        )

                        confirm_exam_del = st.checkbox("Confirm deletion of selected draft")

                        if st.button(
                            "Delete Selected Draft",
                            type="secondary",
                            use_container_width=True,
                            disabled=not confirm_exam_del
                        ):
                            connection = get_connection()
                            try:
                                connection.execute(
                                    """
                                    DELETE FROM examinations
                                    WHERE id = ? AND status = 'draft'
                                    """,
                                    (exam_options[selected_exam],)
                                )
                                connection.commit()
                                st.toast("Draft deleted", icon="🗑️")
                                st.success("Draft examination deleted successfully.")
                                st.rerun()

                            except Exception as error:
                                st.error(f"Unable to delete examination: {error}")

                            finally:
                                connection.close()
                    else:
                        st.caption("There are no draft examinations available to delete.")


# =====================================================
# ROOM MANAGEMENT
# =====================================================

elif page == "Room Management":

    st.title("Examination Room Management 🏫")
    st.caption("Register, visualize capacity, and manage university examination rooms.")

    tab1, tab2, tab3 = st.tabs([
        "➕ Add Room",
        "📋 View Rooms",
        "✏️ Edit / Delete"
    ])

    # -------------------------------------------------
    # ADD ROOM
    # -------------------------------------------------

    with tab1:

        st.subheader("Register New Examination Room")

        with st.form("add_room_form"):

            col1, col2 = st.columns(2)

            with col1:
                room_name = st.text_input(
                    "Room Name / Number *",
                    placeholder="e.g. Room 101"
                )

            with col2:
                capacity = st.number_input(
                    "Seating Capacity *",
                    min_value=1,
                    max_value=500,
                    value=30,
                    step=1
                )

            st.caption("Enter the maximum number of students who can be seated in this room.")

            submitted = st.form_submit_button(
                "Register Room →",
                use_container_width=True
            )

            if submitted:

                if not room_name.strip():
                    st.error("Please enter a room name or number.")
                else:
                    connection = get_connection()
                    try:
                        connection.execute(
                            """
                            INSERT INTO rooms (room_name, capacity)
                            VALUES (?, ?)
                            """,
                            (room_name.strip(), int(capacity))
                        )
                        connection.commit()
                        st.toast(f"{room_name.strip()} added!", icon="🏫")
                        st.success(f"{room_name.strip()} registered successfully!")
                        st.rerun()

                    except Exception as error:
                        if "UNIQUE constraint failed" in str(error):
                            st.error("A room with this name already exists.")
                        else:
                            st.error(f"Unable to register room: {error}")

                    finally:
                        connection.close()

    # -------------------------------------------------
    # VIEW ROOMS
    # -------------------------------------------------

    with tab2:

        st.subheader("Registered Examination Rooms")

        connection = get_connection()
        rooms = pd.read_sql_query(
            """
            SELECT
                id AS 'Room ID',
                room_name AS 'Room Name',
                capacity AS 'Capacity'
            FROM rooms
            ORDER BY room_name
            """,
            connection
        )
        connection.close()

        if rooms.empty:

            st.info("No examination rooms registered yet.")

        else:

            total_rooms = len(rooms)
            total_capacity = int(rooms["Capacity"].sum())
            avg_cap = round(total_capacity / total_rooms, 1)

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Rooms", total_rooms)
            col2.metric("Total Seating Capacity", total_capacity)
            col3.metric("Avg. Room Capacity", avg_cap)

            room_search = st.text_input("🔍 Filter rooms by name", placeholder="Search room...")
            display_rooms = rooms[
                rooms["Room Name"].astype(str).str.contains(room_search.strip(), case=False, regex=False)
            ] if room_search.strip() else rooms

            view_c1, view_c2 = st.columns([1.2, 1], gap="large")
            with view_c1:
                st.dataframe(display_rooms, use_container_width=True, hide_index=True)
            with view_c2:
                if not display_rooms.empty:
                    st.markdown("**Capacity Distribution**")
                    st.bar_chart(display_rooms.set_index("Room Name")["Capacity"])

    # -------------------------------------------------
    # EDIT / DELETE ROOMS
    # -------------------------------------------------

    with tab3:

        st.subheader("Manage Existing Rooms")

        connection = get_connection()
        room_records = connection.execute(
            """
            SELECT id, room_name, capacity
            FROM rooms
            ORDER BY room_name
            """
        ).fetchall()
        connection.close()

        if not room_records:

            st.info("Register a room first to manage it.")

        else:

            room_options = {
                f"{room['room_name']} (Capacity: {room['capacity']})": room["id"]
                for room in room_records
            }

            selected_room_label = st.selectbox(
                "Select Examination Room",
                list(room_options.keys())
            )
            selected_room_id = room_options[selected_room_label]
            selected_room = next(r for r in room_records if r["id"] == selected_room_id)

            st.divider()

            edit_c1, edit_c2 = st.columns(2, gap="large")

            with edit_c1:
                with st.container(border=True):
                    st.markdown("#### ✏️ Update Room Details")

                    with st.form("edit_room_form"):

                        updated_name = st.text_input("Room Name", value=selected_room["room_name"])
                        updated_capacity = st.number_input(
                            "Room Capacity",
                            min_value=1,
                            max_value=500,
                            value=int(selected_room["capacity"]),
                            step=1
                        )

                        update_submitted = st.form_submit_button(
                            "Update Room",
                            use_container_width=True
                        )

                        if update_submitted:

                            if not updated_name.strip():
                                st.error("Room name cannot be empty.")
                            else:
                                connection = get_connection()
                                try:
                                    connection.execute(
                                        """
                                        UPDATE rooms
                                        SET room_name = ?, capacity = ?
                                        WHERE id = ?
                                        """,
                                        (updated_name.strip(), int(updated_capacity), selected_room_id)
                                    )
                                    connection.commit()
                                    st.toast("Room updated!", icon="✅")
                                    st.success("Room details updated successfully!")
                                    st.rerun()

                                except Exception as error:
                                    if "UNIQUE constraint failed" in str(error):
                                        st.error("Another room already uses this name.")
                                    else:
                                        st.error(f"Unable to update room: {error}")

                                finally:
                                    connection.close()

            with edit_c2:
                with st.container(border=True):
                    st.markdown("#### 🗑️ Delete Examination Room")
                    st.warning("Rooms assigned to seating records cannot be deleted.")

                    confirm_delete = st.checkbox(
                        f"I confirm that I want to delete {selected_room['room_name']}"
                    )

                    if st.button(
                        "Delete Selected Room",
                        type="secondary",
                        use_container_width=True,
                        disabled=not confirm_delete
                    ):

                        connection = get_connection()
                        try:
                            connection.execute("DELETE FROM rooms WHERE id = ?", (selected_room_id,))
                            connection.commit()
                            st.toast("Room deleted", icon="🗑️")
                            st.success("Room deleted successfully!")
                            st.rerun()

                        except Exception as error:
                            if "FOREIGN KEY constraint failed" in str(error):
                                st.error("This room is linked to seating records and cannot be deleted.")
                            else:
                                st.error(f"Unable to delete room: {error}")

                        finally:
                            connection.close()


# =====================================================
# UPLOAD SEATING ARRANGEMENT
# =====================================================

elif page == "Upload Seating Arrangement":

    import fitz
    import hashlib

    from services.seating_parser import parse_seating_text
    from services.seating_validator import validate_seating_records
    from services.seating_storage import save_seating_draft

    st.title("Seating Arrangement Processing 📄")
    st.caption("Select an examination, upload its seating PDF, and validate student allocations.")
    st.info("Seating records remain private until administrator review and approval.")

    connection = get_connection()
    exam_rows = connection.execute(
        """
        SELECT id, name, subject_name, subject_code, exam_date
        FROM examinations
        ORDER BY exam_date DESC
        """
    ).fetchall()
    connection.close()

    if not exam_rows:

        st.warning("No examinations found. Create an examination in Exam Management first.")

    else:

        exam_options = {}
        for exam in exam_rows:
            label = f"{exam['name']} | {exam['subject_name']} | {exam['exam_date']}"
            if exam["subject_code"]:
                label += f" | {exam['subject_code']}"
            exam_options[exam["id"]] = label

        # STEP 1: SELECT EXAMINATION
        with st.container(border=True):
            st.subheader("Step 1: Select Examination")

            selected_exam_id = st.selectbox(
                "Choose the examination",
                options=list(exam_options.keys()),
                format_func=lambda exam_id: exam_options[exam_id],
                key="selected_seating_exam"
            )

            selected_exam = next(exam for exam in exam_rows if exam["id"] == selected_exam_id)
            st.success(f"Selected: {selected_exam['name']} — {selected_exam['subject_name']}")

        st.write("")

        # STEP 2: UPLOAD PDF
        with st.container(border=True):
            st.subheader("Step 2: Upload Seating PDF")

            uploaded_file = st.file_uploader(
                "Choose Official Seating Arrangement PDF",
                type=["pdf"],
                key="seating_pdf_upload"
            )

            if uploaded_file:

                pdf_bytes = uploaded_file.getvalue()
                pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()
                current_signature = f"{selected_exam_id}:{pdf_hash}"

                st.success(f"Uploaded: {uploaded_file.name}")

                col1, col2 = st.columns(2)
                col1.metric("File Size", f"{uploaded_file.size / 1024:.2f} KB")
                col2.metric("File Format", "PDF")

                # STEP 3: EXTRACT AND VALIDATE
                st.subheader("Step 3: Extract and Validate")

                if st.button(
                    "🔍 Extract and Validate Seating",
                    type="primary",
                    use_container_width=True
                ):

                    st.session_state["seating_validation"] = None
                    st.session_state["seating_signature"] = None
                    st.session_state["seating_saved_signature"] = None

                    pdf_document = None

                    try:
                        with st.spinner("Reading PDF and validating seating records..."):
                            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

                            if pdf_document.is_encrypted:
                                st.error("This PDF is password-protected.")
                            else:
                                extracted_pages = [page.get_text("text") for page in pdf_document]
                                full_text = "\n".join(extracted_pages)

                                if not full_text.strip():
                                    st.warning("No selectable text was found. OCR support will be needed for scanned PDFs.")
                                else:
                                    records = parse_seating_text(full_text)

                                    if not records:
                                        st.warning("No seating records were detected. Please check the PDF format.")
                                    else:
                                        result = validate_seating_records(records)

                                        st.session_state["seating_validation"] = result
                                        st.session_state["seating_signature"] = current_signature
                                        st.session_state["seating_pdf_bytes"] = pdf_bytes
                                        st.session_state["seating_pdf_filename"] = uploaded_file.name
                                        st.session_state["seating_exam_id"] = selected_exam_id
                                        st.toast("Validation complete!", icon="✅")

                    except Exception as error:
                        st.error(f"PDF processing failed: {error}")

                    finally:
                        if pdf_document is not None:
                            pdf_document.close()

                stored_result = st.session_state.get("seating_validation")
                stored_signature = st.session_state.get("seating_signature")

                if stored_result is not None and stored_signature == current_signature:

                    result = stored_result

                    st.divider()
                    st.subheader("Step 4 & 5: Detection & Validation Summary")

                    col3, col4, col5 = st.columns(3)
                    col3.metric("Total Detected Records", result["total"])
                    col4.metric("Valid Records", result["valid"])
                    col5.metric("Invalid Records", result["invalid"])

                    results_df = pd.DataFrame(result["records"])

                    if "Room" in results_df.columns and not results_df.empty:
                        with st.expander("📊 View Room-wise Seat Distribution", expanded=True):
                            st.bar_chart(results_df["Room"].value_counts())

                    st.subheader("Step 6: Administrator Review")
                    st.write("**Selected Examination:**", selected_exam["name"], "| **Subject:**", selected_exam["subject_name"])

                    rev_tab1, rev_tab2, rev_tab3 = st.tabs([
                        f"All Records ({len(results_df)})",
                        f"Valid ({result['valid']})",
                        f"Invalid ({result['invalid']})"
                    ])

                    valid_df = results_df[results_df["Validation Status"] == "Valid"]
                    invalid_df = results_df[results_df["Validation Status"] == "Invalid"]

                    with rev_tab1:
                        st.dataframe(results_df, use_container_width=True, hide_index=True)
                    with rev_tab2:
                        st.dataframe(valid_df, use_container_width=True, hide_index=True)
                    with rev_tab3:
                        if invalid_df.empty:
                            st.success("No invalid records found.")
                        else:
                            st.dataframe(invalid_df, use_container_width=True, hide_index=True)

                    if result["invalid"] == 0:
                        st.success("All seating records passed validation.")
                    else:
                        st.warning(f"{result['invalid']} record(s) need correction.")

                    csv_data = results_df.to_csv(index=False).encode("utf-8")

                    st.download_button(
                        "⬇️ Download Validation Report",
                        data=csv_data,
                        file_name="ExamEase_Validation_Report.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                    st.divider()
                    st.subheader("Step 7: Save Seating Arrangement")

                    already_saved = st.session_state.get("seating_saved_signature") == current_signature

                    if result["invalid"] == 0:

                        if already_saved:
                            st.success("This seating arrangement has already been saved as a draft.")
                        else:
                            st.success("All records are valid. This arrangement is eligible to be saved.")

                            if st.button(
                                "💾 Save Seating as Draft",
                                type="primary",
                                use_container_width=True
                            ):

                                save_result = save_seating_draft(
                                    selected_exam_id,
                                    result["records"],
                                    st.session_state["seating_pdf_bytes"]
                                )

                                if save_result["success"]:
                                    st.session_state["seating_saved_signature"] = current_signature
                                    st.toast("Saved as draft!", icon="💾")
                                    st.success(save_result["message"])
                                    st.metric("Records Saved", save_result["records_saved"])
                                    st.info("This version is saved as an unapproved draft. It has NOT been published.")
                                else:
                                    st.error("Could not save seating: " + save_result["message"])

                    else:
                        st.error("Saving is disabled because some records are invalid. Correct the errors and validate again.")

                    st.caption("Only fully validated arrangements can be saved.")

                else:
                    st.info("Click Extract and Validate Seating to process this PDF. Your results will remain available when you click Save.")

            else:
                st.info("Upload a seating PDF to begin processing.")


# =====================================================
# SEATING VERSION HISTORY
# =====================================================

elif page == "Seating Version History":

    st.title("Seating Version History 🕒")
    st.caption("Track uploaded seating arrangements, review versions, and manage approval decisions.")

    admin_id = st.session_state["admin_user"]["id"]

    st.divider()

    connection = get_connection()

    try:
        versions = [
            dict(row)
            for row in connection.execute(
                """
                SELECT
                    sv.id AS version_id,
                    sv.examination_id,
                    sv.version,
                    sv.uploaded_file,
                    sv.status,
                    sv.created_at,
                    sv.approved_by,
                    sv.rejection_reason,
                    sv.decided_at,
                    e.name AS examination_name,
                    e.subject_name,
                    e.subject_code,
                    e.exam_date,
                    e.branch,
                    e.semester
                FROM seating_versions sv
                LEFT JOIN examinations e
                    ON sv.examination_id = e.id
                ORDER BY
                    sv.created_at DESC,
                    sv.version DESC
                """
            ).fetchall()
        ]
    except Exception as error:
        versions = []
        st.error(f"Unable to load seating history: {error}")
    finally:
        connection.close()

    total_versions = len(versions)
    pending_count = sum(1 for item in versions if item["status"] == "Pending")
    approved_count = sum(1 for item in versions if item["status"] == "Approved")
    rejected_count = sum(1 for item in versions if item["status"] == "Rejected")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Versions", total_versions)
    col2.metric("Pending Review", pending_count)
    col3.metric("Approved", approved_count)
    col4.metric("Rejected", rejected_count)

    st.divider()
    st.subheader("Browse Seating Versions")

    filter_col1, filter_col2, filter_col3 = st.columns([1, 1.5, 1.5])

    with filter_col1:
        selected_status = st.selectbox(
            "Filter by Status",
            ["All", "Pending", "Approved", "Rejected"],
            key="history_status_filter"
        )

    examination_names = sorted(
        set(item["examination_name"] for item in versions if item["examination_name"])
    )

    with filter_col2:
        selected_exam = st.selectbox(
            "Filter by Examination",
            ["All"] + examination_names,
            key="history_exam_filter"
        )

    with filter_col3:
        history_search = st.text_input("🔍 Search Subject / Code", placeholder="Filter versions...")

    filtered_versions = versions

    if selected_status != "All":
        filtered_versions = [item for item in filtered_versions if item["status"] == selected_status]

    if selected_exam != "All":
        filtered_versions = [item for item in filtered_versions if item["examination_name"] == selected_exam]

    if history_search.strip():
        hq = history_search.strip().lower()
        filtered_versions = [
            item for item in filtered_versions
            if hq in str(item.get("subject_name", "")).lower()
            or hq in str(item.get("subject_code", "")).lower()
            or hq in str(item.get("examination_name", "")).lower()
        ]

    st.caption(f"Showing {len(filtered_versions)} of {total_versions} versions.")
    st.divider()

    if not filtered_versions:

        st.info("No seating versions match the selected filters.")

    else:

        for item in filtered_versions:

            version_id = item["version_id"]
            status = item["status"]
            status_icon = "🟢" if status == "Approved" else "🟡" if status == "Pending" else "🔴"
            exam_name = item["examination_name"] or f"Examination ID {item['examination_id']}"

            with st.expander(
                f"{status_icon} {exam_name} | Version {item['version']} | {status}",
                expanded=(status == "Pending")
            ):

                info_col1, info_col2 = st.columns(2)

                with info_col1:
                    st.markdown("**Examination Details**")
                    st.write(f"Examination: {exam_name}")
                    st.write(f"Subject: {item['subject_name'] or 'Not available'}")
                    st.write(f"Subject Code: {item['subject_code'] or 'Not available'}")
                    st.write(f"Exam Date: {item['exam_date'] or 'Not available'}")

                with info_col2:
                    st.markdown("**Version Details**")
                    st.write(f"Version ID: {version_id}")
                    st.write(f"Version Number: {item['version']}")
                    st.write(f"Branch: {item['branch'] or 'Not available'}")
                    st.write(f"Semester: {item['semester'] or 'Not available'}")

                st.write(f"Uploaded At: {item['created_at'] or 'Not available'}")

                file_path = item["uploaded_file"] or ""
                file_name = file_path.replace("\\", "/").split("/")[-1] if file_path else "Not available"
                st.write(f"Uploaded PDF: {file_name}")

                st.markdown(f"**Current Status:** {status}")

                if status == "Approved":
                    st.success("This seating version has been approved.")
                    st.write(f"Approved By Admin ID: {item['approved_by'] or 'Not available'}")
                    st.write(f"Decision Date: {item['decided_at'] or 'Not available'}")

                elif status == "Rejected":
                    st.error("This seating version was rejected.")
                    st.write(f"Rejection Reason: {item['rejection_reason'] or 'Not provided'}")
                    st.write(f"Decision Date: {item['decided_at'] or 'Not available'}")

                elif status == "Pending":
                    st.warning("This version is waiting for administrator review.")
                    st.markdown("### Review Actions")

                    approve_col, reject_col = st.columns(2)

                    with approve_col:
                        if st.button(
                            "✅ Approve Version",
                            key=f"approve_version_{version_id}",
                            use_container_width=True
                        ):
                            success, message = approve_seating(version_id, admin_id)
                            if success:
                                st.toast("Version approved!", icon="🟢")
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)

                    with reject_col:
                        rejection_reason = st.text_area(
                            "Reason for rejection",
                            key=f"reject_reason_{version_id}",
                            placeholder="Explain why this seating arrangement needs correction...",
                            max_chars=1000
                        )

                        if st.button(
                            "❌ Reject Version",
                            key=f"reject_version_{version_id}",
                            use_container_width=True
                        ):
                            success, message = reject_seating(version_id, admin_id, rejection_reason)
                            if success:
                                st.toast("Version rejected", icon="🔴")
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)


# =====================================================
# SEAT VALIDATION
# =====================================================

elif page == "Seat Validation":

    st.title("Seat Validation 🔍")
    st.caption("Review student allocations, validation results, and seating errors.")

    result = st.session_state.get("seating_validation")

    if not result:

        st.info("No seating validation results are available yet.")

        with st.container(border=True):
            st.markdown("### How to get started")
            st.write("1. Open **Upload Seating Arrangement**.")
            st.write("2. Select an examination and upload its PDF.")
            st.write("3. Click **Extract and Validate Seating**.")
            st.write("4. Return here to inspect your validation report.")

            st.button(
                "Go to Upload Seating Arrangement →",
                on_click=navigate_to,
                args=("Upload Seating Arrangement",)
            )

    else:

        records = result.get("records", [])
        total = result.get("total", 0)
        valid = result.get("valid", 0)
        invalid = result.get("invalid", 0)

        results_df = pd.DataFrame(records)

        st.subheader("Validation Overview")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Records", total)
        col2.metric("Valid Records", valid)
        col3.metric("Invalid Records", invalid)

        percentage = (valid / total) * 100 if total > 0 else 0

        st.markdown("### Validation Success Rate")
        st.progress(percentage / 100)
        st.write(f"**{percentage:.1f}%** records passed validation.")

        if invalid == 0 and total > 0:
            st.success("Excellent! All student seating records are valid.")
        elif invalid > 0:
            st.warning(f"{invalid} records require correction before the arrangement can be saved.")
        else:
            st.info("No records are available.")

        st.divider()
        st.subheader("Student Validation Records")

        filter_col1, filter_col2, filter_col3 = st.columns([1, 1, 1.5])

        with filter_col1:
            status_filter = st.selectbox(
                "Filter by validation status",
                ["All Records", "Valid", "Invalid"],
                key="seat_validation_status_filter"
            )

        with filter_col2:
            room_list = sorted(results_df["Room"].dropna().astype(str).unique().tolist()) if "Room" in results_df.columns else []
            room_filter = st.selectbox("Filter by Room", ["All Rooms"] + room_list)

        with filter_col3:
            search_text = st.text_input(
                "Search PRN, student or room",
                placeholder="Enter PRN, name or room...",
                key="seat_validation_search"
            )

        filtered_df = results_df.copy()

        if status_filter != "All Records":
            filtered_df = filtered_df[filtered_df["Validation Status"] == status_filter]

        if room_filter != "All Rooms" and "Room" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["Room"].astype(str) == room_filter]

        if search_text.strip():
            search_text = search_text.strip()
            searchable_columns = ["PRN", "Student Name", "Room", "Seat Number", "Errors"]
            search_mask = filtered_df[searchable_columns].fillna("").astype(str).apply(
                lambda column: column.str.contains(search_text, case=False, regex=False)
            ).any(axis=1)
            filtered_df = filtered_df[search_mask]

        st.caption(f"Displaying {len(filtered_df)} of {total} records.")
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Validation Error Analysis")

        invalid_df = results_df[results_df["Validation Status"] == "Invalid"]

        if invalid_df.empty:
            st.success("No validation errors detected.")
        else:
            from collections import Counter

            error_counts = Counter()
            for errors in invalid_df["Errors"]:
                for error in str(errors).split(";"):
                    error = error.strip()
                    if error and error != "None":
                        error_counts[error] += 1

            err_c1, err_c2 = st.columns([1, 1.2], gap="large")
            with err_c1:
                st.write("**Common validation problems**")
                for error, count in error_counts.most_common():
                    st.write(f"- {error}: **{count}** record(s)")
            with err_c2:
                if error_counts:
                    err_chart_df = pd.DataFrame(error_counts.items(), columns=["Error", "Count"]).set_index("Error")
                    st.bar_chart(err_chart_df)

            with st.expander("View all invalid student records"):
                st.dataframe(invalid_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Download Reports")

        download_col1, download_col2 = st.columns(2)

        all_csv = results_df.to_csv(index=False).encode("utf-8")
        invalid_csv = invalid_df.to_csv(index=False).encode("utf-8")

        with download_col1:
            st.download_button(
                "⬇️ Download Complete Report",
                data=all_csv,
                file_name="ExamEase_Complete_Validation.csv",
                mime="text/csv",
                use_container_width=True
            )

        with download_col2:
            st.download_button(
                "⬇️ Download Invalid Records",
                data=invalid_csv,
                file_name="ExamEase_Invalid_Records.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.caption("Correct invalid records in the source arrangement, then upload and validate the PDF again.")


# =====================================================
# PUBLISH SEATING
# =====================================================

elif page == "Publish Seating":

    from datetime import datetime, timedelta

    st.title("Publish Examination Seating 🚀")
    st.caption("Schedule and manage the secure release of approved examination seating arrangements.")

    admin_id = st.session_state["admin_user"]["id"]

    st.divider()
    st.subheader("Publication Processing")

    process_clicked = st.button(
        "↻ Process Due Publications",
        type="primary",
        use_container_width=True,
        key="process_due_publications_button"
    )

    if process_clicked:
        with st.spinner("Checking and publishing due arrangements..."):
            success, result = publish_due_seatings(admin_id)

        if success:
            if result > 0:
                st.toast(f"Published {result} seating arrangement(s)!", icon="🚀")
                st.success(f"{result} seating publication(s) released successfully!")
            else:
                st.info("No due publications found. Future schedules remain scheduled.")
        else:
            st.error(f"Publication processing failed: {result}")
    else:
        success, result = publish_due_seatings(admin_id)
        if success and result > 0:
            st.success(f"{result} seating publication(s) released successfully!")
        elif not success:
            st.error(f"Publication processing failed: {result}")

    st.divider()
    st.subheader("Schedule a New Publication")

    connection = get_connection()
    try:
        examinations = [
            dict(row)
            for row in connection.execute("""
                SELECT id, name, exam_date, start_time, release_time
                FROM examinations
                ORDER BY exam_date DESC
            """).fetchall()
        ]
    finally:
        connection.close()

    if not examinations:
        st.warning("No examinations are available. Create an examination first.")
    else:
        with st.container(border=True):
            selected_exam = st.selectbox(
                "Select Examination",
                examinations,
                format_func=lambda exam: f"{exam['name']} ({exam['exam_date']})",
                key="publication_exam"
            )

            st.success(f"Selected Examination: {selected_exam['name']}")

            connection = get_connection()
            try:
                approved_versions = [
                    dict(row)
                    for row in connection.execute("""
                        SELECT id, version, created_at
                        FROM seating_versions
                        WHERE examination_id = ?
                          AND status = 'Approved'
                        ORDER BY version DESC
                    """, (selected_exam["id"],)).fetchall()
                ]
            finally:
                connection.close()

            if not approved_versions:
                st.warning(
                    "No approved seating versions are available. "
                    "Approve a seating version before scheduling publication."
                )
            else:
                selected_version = st.selectbox(
                    "Select Approved Seating Version",
                    approved_versions,
                    format_func=lambda version: f"Version {version['version']} (Created: {version['created_at']})",
                    key="publication_version"
                )

                st.divider()
                st.subheader("Publication Settings")

                exam_date = datetime.strptime(selected_exam["exam_date"], "%Y-%m-%d").date()

                if selected_exam["release_time"]:
                    default_time = datetime.strptime(selected_exam["release_time"], "%H:%M").time()
                else:
                    exam_start = datetime.strptime(selected_exam["start_time"], "%H:%M")
                    default_time = (exam_start - timedelta(minutes=30)).time()

                st.info("The default release time is 30 minutes before the exam, unless a different release time has been configured.")

                col1, col2 = st.columns(2)
                with col1:
                    release_date = st.date_input(
                        "Publication Date",
                        value=exam_date,
                        key=f"publication_date_{selected_exam['id']}"
                    )
                with col2:
                    release_time = st.time_input(
                        "Publication Time",
                        value=default_time,
                        key=f"publication_time_{selected_exam['id']}"
                    )

                release_datetime = datetime.combine(release_date, release_time)
                delta = release_datetime - datetime.now()

                if delta.total_seconds() > 0:
                    days = delta.days
                    hours, rem = divmod(delta.seconds, 3600)
                    mins = rem // 60
                    st.caption(
                        f"🕒 Scheduled release: **{release_datetime.strftime('%d %B %Y, %I:%M %p')}** "
                        f"(in {days}d {hours}h {mins}m)"
                    )
                else:
                    st.caption(f"🕒 Selected time: **{release_datetime.strftime('%d %B %Y, %I:%M %p')}** (in the past)")

                if st.button(
                    "📅 Schedule Seating Publication",
                    type="primary",
                    use_container_width=True,
                    key="schedule_publication_button"
                ):
                    if release_datetime <= datetime.now():
                        st.error("Please select a future publication date and time.")
                    else:
                        success, message = schedule_publication(
                            selected_exam["id"],
                            selected_version["id"],
                            release_datetime.isoformat(timespec="seconds")
                        )
                        if success:
                            st.toast("Publication scheduled!", icon="📅")
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

    st.divider()
    st.subheader("Publication Schedule & History")

    connection = get_connection()
    try:
        publication_data = [
            dict(row)
            for row in connection.execute("""
                SELECT
                    sp.id,
                    e.name AS examination,
                    e.exam_date,
                    sv.version,
                    sp.scheduled_release_at,
                    sp.published_at,
                    sp.status
                FROM seating_publications sp
                JOIN examinations e
                    ON e.id = sp.examination_id
                JOIN seating_versions sv
                    ON sv.id = sp.seating_version_id
                ORDER BY sp.id DESC
            """).fetchall()
        ]
    finally:
        connection.close()

    if publication_data:
        scheduled_count = sum(1 for item in publication_data if item["status"] == "Scheduled")
        published_count = sum(1 for item in publication_data if item["status"] == "Published")

        col1, col2 = st.columns(2)
        col1.metric("Scheduled Publications", scheduled_count)
        col2.metric("Published Arrangements", published_count)

        pub_df = pd.DataFrame(publication_data)
        pub_status_flt = st.selectbox("Filter Publication History", ["All", "Scheduled", "Published"])
        if pub_status_flt != "All":
            pub_df = pub_df[pub_df["status"] == pub_status_flt]

        st.dataframe(pub_df, use_container_width=True, hide_index=True)
    else:
        st.info("No seating publications have been scheduled yet.")


# =====================================================
# STUDENT PORTAL
# =====================================================

elif page == "Student Portal":

    st.title("Student Seating Portal 🎓")
    st.caption("A secure portal for students to access their examination seating details.")
    st.info("Student PRN verification and secure seating access will be developed in this module.")