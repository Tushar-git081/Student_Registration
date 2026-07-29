"""
Student Registration System — Web version (Streamlit)

Converted from a tkinter desktop app. Run locally with:
    streamlit run main.py

Deploy on Render with a start command like:
    streamlit run main.py --server.port $PORT --server.address 0.0.0.0

Environment variables expected (set these in Render's dashboard, NOT in code):
    DB_HOST      (e.g. your MySQL host)
    DB_NAME      (e.g. PROJECT)
    DB_USER      (e.g. root)
    DB_PASSWORD
"""

import os
from datetime import date

import streamlit as st
import mysql.connector
from mysql.connector import Error
from PIL import Image

# Optional: only import these if the files exist in your project.
# from database import create_db, create_table
# from BotUI import main12  # BotUI's tkinter UI will need its own web rewrite

st.set_page_config(page_title="Student Registration System", layout="wide")

CLASS_OPTIONS = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
    "B.A", "M.A", "BCA", "MCA", "B.com", "M.com", "BBA", "MBA",
    "B.tech", "M.tech", "B.pharma", "D.pharma", "M.pharma",
]

IMAGE_DIR = "student_images"


# --------------------------------------------------------------------------
# Database helpers
# --------------------------------------------------------------------------
def get_connection():
    """Open a MySQL connection using environment variables (never hardcode
    credentials in source code — especially not in something you deploy)."""
    try:
        connection = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            database=os.environ.get("DB_NAME", "PROJECT"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", ""),
        )
        if connection.is_connected():
            return connection
    except Error as e:
        st.error(f"Error connecting to MySQL: {e}")
    return None


def generate_registration_no():
    connection = get_connection()
    if connection is None:
        return None
    cursor = connection.cursor()
    cursor.execute("SELECT MAX(registration_no) FROM admin")
    max_reg_no = cursor.fetchone()[0]
    cursor.close()
    connection.close()
    return 1 if max_reg_no is None else max_reg_no + 1


def save_student(data: dict, image_file):
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    insert_query = """
        INSERT INTO admin
        (registration_no, name, dob, gender, class, religion, skill,
         father_name, mother_name, father_occupation, mother_occupation)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        data["registration_no"], data["name"], data["dob"], data["gender"],
        data["class1"], data["religion"], data["skills"], data["father"],
        data["mother"], data["father_occu"], data["mother_occu"],
    )
    try:
        cursor.execute(insert_query, values)
        connection.commit()
        st.success("Data submitted successfully")
    except Error as e:
        st.error(f"Error inserting data: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

    with open("records.txt", "a") as f:
        f.write(f"{values}\n")

    if image_file is not None:
        save_student_image(image_file, data["name"])

    return True


def update_student(data: dict, image_file):
    connection = get_connection()
    if connection is None:
        return False

    cursor = connection.cursor()
    update_query = """
        UPDATE admin
        SET name=%s, dob=%s, gender=%s, class=%s, religion=%s, skill=%s,
            father_name=%s, mother_name=%s, father_occupation=%s, mother_occupation=%s
        WHERE registration_no=%s
    """
    values = (
        data["name"], data["dob"], data["gender"], data["class1"],
        data["religion"], data["skills"], data["father"], data["mother"],
        data["father_occu"], data["mother_occu"], data["registration_no"],
    )
    try:
        cursor.execute(update_query, values)
        connection.commit()
        st.success("Data updated successfully")
    except Error as e:
        st.error(f"Error updating data: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

    with open("records.txt", "a") as f:
        f.write(f"Updated: {values}\n")

    if image_file is not None:
        save_student_image(image_file, data["name"])

    return True


def search_student(reg_no: str):
    connection = get_connection()
    if connection is None:
        return None
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT * FROM admin WHERE registration_no = %s", (reg_no,))
        result = cursor.fetchone()
        return result
    except Error as e:
        st.error(f"Error fetching data: {e}")
        return None
    finally:
        cursor.close()
        connection.close()


def save_student_image(image_file, student_name: str):
    os.makedirs(IMAGE_DIR, exist_ok=True)
    path = os.path.join(IMAGE_DIR, f"{student_name}.jpg")
    image = Image.open(image_file)
    image.convert("RGB").save(path)
    return path


# --------------------------------------------------------------------------
# Session state defaults
# --------------------------------------------------------------------------
defaults = {
    "registration_no": None,
    "name": "", "dob": "", "gender": "Male", "class1": CLASS_OPTIONS[0],
    "religion": "", "skills": "", "father": "", "mother": "",
    "father_occu": "", "mother_occu": "",
    "loaded_image_path": None,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

if st.session_state["registration_no"] is None:
    st.session_state["registration_no"] = generate_registration_no()


def clear_form():
    for key, val in defaults.items():
        st.session_state[key] = val
    st.session_state["registration_no"] = generate_registration_no()


# --------------------------------------------------------------------------
# UI
# --------------------------------------------------------------------------
st.markdown(
    "<div style='background:#c36464;color:white;padding:12px;text-align:center;"
    "font-size:24px;font-weight:bold;'>STUDENT REGISTRATION</div>",
    unsafe_allow_html=True,
)
st.caption("Email: tslal043@gmail.com")

# --- Search / lookup ---
with st.expander("🔍 Search existing student", expanded=False):
    search_col1, search_col2 = st.columns([3, 1])
    search_reg_no = search_col1.text_input("Registration No to search")
    if search_col2.button("Search"):
        result = search_student(search_reg_no)
        if result:
            st.session_state["registration_no"] = result[0]
            st.session_state["name"] = result[1]
            st.session_state["dob"] = str(result[2])
            st.session_state["gender"] = result[3]
            st.session_state["class1"] = result[4]
            st.session_state["religion"] = result[5]
            st.session_state["skills"] = result[6]
            st.session_state["father"] = result[7]
            st.session_state["mother"] = result[8]
            st.session_state["father_occu"] = result[9]
            st.session_state["mother_occu"] = result[10]
            existing_image = os.path.join(IMAGE_DIR, f"{result[1]}.jpg")
            st.session_state["loaded_image_path"] = (
                existing_image if os.path.exists(existing_image) else None
            )
            st.success("Student found — form populated below.")
        else:
            st.warning("No student found with this registration number.")

st.divider()

col_reg, col_date = st.columns(2)
col_reg.text_input("Registration No", value=str(st.session_state["registration_no"]), disabled=True)
col_date.text_input("Date", value=date.today().strftime("%d/%m/%Y"), disabled=True)

st.subheader("Student's Details")
c1, c2 = st.columns(2)
with c1:
    st.session_state["name"] = st.text_input("Full Name", value=st.session_state["name"])
    st.session_state["dob"] = st.text_input("Date of Birth (DD/MM/YYYY)", value=st.session_state["dob"])
    st.session_state["gender"] = st.radio("Gender", ["Male", "Female"],
                                           index=0 if st.session_state["gender"] == "Male" else 1,
                                           horizontal=True)
with c2:
    st.session_state["class1"] = st.selectbox(
        "Class", CLASS_OPTIONS,
        index=CLASS_OPTIONS.index(st.session_state["class1"]) if st.session_state["class1"] in CLASS_OPTIONS else 0,
    )
    st.session_state["religion"] = st.text_input("Religion", value=st.session_state["religion"])
    st.session_state["skills"] = st.text_input("Skills", value=st.session_state["skills"])

st.subheader("Parent's Details")
p1, p2 = st.columns(2)
with p1:
    st.session_state["father"] = st.text_input("Father's Name", value=st.session_state["father"])
    st.session_state["father_occu"] = st.text_input("Father's Occupation", value=st.session_state["father_occu"])
with p2:
    st.session_state["mother"] = st.text_input("Mother's Name", value=st.session_state["mother"])
    st.session_state["mother_occu"] = st.text_input("Mother's Occupation", value=st.session_state["mother_occu"])

st.subheader("Student Photo")
img_tab1, img_tab2 = st.tabs(["Upload a photo", "Use camera"])
uploaded_image = None
with img_tab1:
    uploaded_image = st.file_uploader("Choose a JPG or PNG", type=["jpg", "jpeg", "png"])
with img_tab2:
    camera_image = st.camera_input("Take a photo")
    if camera_image is not None:
        uploaded_image = camera_image

preview_image = uploaded_image or st.session_state.get("loaded_image_path")
if preview_image:
    st.image(preview_image, width=190)

st.divider()

b1, b2, b3 = st.columns(3)

if b1.button("💾 Save", use_container_width=True, type="primary"):
    data = {
        "registration_no": st.session_state["registration_no"],
        "name": st.session_state["name"], "dob": st.session_state["dob"],
        "gender": st.session_state["gender"], "class1": st.session_state["class1"],
        "religion": st.session_state["religion"], "skills": st.session_state["skills"],
        "father": st.session_state["father"], "mother": st.session_state["mother"],
        "father_occu": st.session_state["father_occu"], "mother_occu": st.session_state["mother_occu"],
    }
    required = [data["name"], data["dob"], data["gender"], data["class1"],
                data["religion"], data["skills"], data["father"], data["mother"],
                data["father_occu"], data["mother_occu"]]
    if not all(required):
        st.error("All fields are required")
    else:
        if save_student(data, uploaded_image):
            clear_form()
            st.rerun()

if b2.button("✏️ Update", use_container_width=True):
    data = {
        "registration_no": st.session_state["registration_no"],
        "name": st.session_state["name"], "dob": st.session_state["dob"],
        "gender": st.session_state["gender"], "class1": st.session_state["class1"],
        "religion": st.session_state["religion"], "skills": st.session_state["skills"],
        "father": st.session_state["father"], "mother": st.session_state["mother"],
        "father_occu": st.session_state["father_occu"], "mother_occu": st.session_state["mother_occu"],
    }
    if update_student(data, uploaded_image):
        clear_form()
        st.rerun()

if b3.button("🔄 Reset", use_container_width=True):
    clear_form()
    st.rerun()
