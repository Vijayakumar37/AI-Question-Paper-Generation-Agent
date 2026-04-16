import streamlit as st
import requests
import os

API_URL = "http://localhost:8000"

st.markdown("""
<style>
    /* Premium Gaming Theme - Dark Mode with Neon Accents */
    .stApp {
        background-color: #0d0f1a;
        color: #e2e8f0;
    }
    
    h1, h2, h3 {
        color: #00f0ff !important;
        font-family: 'Courier New', Courier, monospace;
        text-shadow: 0 0 5px #00f0ff, 0 0 10px #0000ff;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #ff0055 0%, #aa00ff 100%);
        color: white;
        border: none;
        border-radius: 8px;
        box-shadow: 0 4px 15px rgba(255, 0, 85, 0.4);
        transition: all 0.3s ease;
        font-weight: bold;
        letter-spacing: 1px;
    }
    
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 6px 20px rgba(170, 0, 255, 0.6);
        border: none;
        color: white;
    }
    
    /* Inputs Styling */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stSelectbox>div>div>div {
        background-color: #1a1c2c;
        color: #00f0ff;
        border: 1px solid #3b285b;
        border-radius: 5px;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #131526;
        border-right: 2px solid #3b285b;
    }
    
    .stAlert {
        background-color: rgba(255, 0, 85, 0.1);
        color: #ff0055;
        border: 1px solid #ff0055;
    }
    
    div[data-baseweb="select"] > div {
        background-color: #1a1c2c;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎮 AI Question Paper Generation Agent")

if "token" not in st.session_state:
    st.session_state.token = None
if "role" not in st.session_state:
    st.session_state.role = None


def login_register_page():
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.header("Login to Access")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_pass")
        
        if st.button("Login"):
            response = requests.post(f"{API_URL}/auth/login", json={
                "username": username,
                "password": password
            })
            
            if response.status_code == 200:
                data = response.json()
                st.session_state.token = data["access_token"]
                
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                prof_resp = requests.get(f"{API_URL}/protected", headers=headers)
                if prof_resp.status_code == 200:
                    st.session_state.role = prof_resp.json().get("role")
                    st.success(f"Logged in successfully as {st.session_state.role}")
                    st.rerun()
                else:
                    st.error("Login successful, but failed to fetch profile.")
            else:
                st.error("Invalid credentials or login failed.")
                
    with tab2:
        st.header("Register New Account")
        reg_name = st.text_input("Full Name", key="reg_name")
        reg_user = st.text_input("Username", key="reg_user")
        reg_pass = st.text_input("Password", type="password", key="reg_pass")
        reg_role = st.selectbox("Role", ["Professor", "HOD"], key="reg_role")
        
        if st.button("Register Instance"):
            response = requests.post(f"{API_URL}/auth/register", json={
                "name": reg_name,
                "username": reg_user,
                "password": reg_pass,
                "role": reg_role
            })
            
            if response.status_code == 200:
                st.success("Registration successful! Please proceed to Login.")
            else:
                st.error(f"Registration failed: {response.text}")


def logout():
    st.session_state.token = None
    st.session_state.role = None
    st.rerun()


if not st.session_state.token:
    login_register_page()
else:
    st.sidebar.button("Logout", on_click=logout)
    
    # Navigation
    menu = ["Dashboard", "HOD Config", "Upload PDF", "Generate Questions", "Question Bank", "Generate Paper", "Chatbot"]
    choice = st.sidebar.selectbox("Navigation", menu)
    
    def get_headers():
        return {"Authorization": f"Bearer {st.session_state.token}"}

    def fetch_subjects():
        try:
            resp = requests.get(f"{API_URL}/subjects/", headers=get_headers())
            if resp.status_code == 200:
                return resp.json()
        except:
            pass
        return []

    def fetch_sections():
        try:
            resp = requests.get(f"{API_URL}/sections/", headers=get_headers())
            if resp.status_code == 200:
                return resp.json()
        except:
            pass
        return []

    def fetch_departments():
        try:
            resp = requests.get(f"{API_URL}/departments/", headers=get_headers())
            if resp.status_code == 200:
                return resp.json()
        except:
            pass
        return []

    if choice == "Dashboard":
        st.subheader(f"Welcome to the AI Question Paper Generation Agent")
        st.write(f"Logged in as: **{st.session_state.role}**")
        st.write("Use the sidebar to navigate the platform.")
        
    elif choice == "HOD Config":
        st.subheader("HOD Configuration Dashboard")
        if st.session_state.role != "HOD":
            st.error("Access Restricted. Only HODs can configure system data.")
        else:
            tab_dept, tab_sub, tab_sec = st.tabs(["Departments", "Subjects", "Class Sections"])
            
            with tab_dept:
                st.write("### Add New Department")
                dept_name = st.text_input("Department Name")
                if st.button("Create Department", key="btn_dept"):
                    resp = requests.post(f"{API_URL}/departments/", headers=get_headers(), json={"name": dept_name})
                    if resp.status_code == 200:
                        st.success(f"Department '{dept_name}' created!")
                    else:
                        st.error(f"Failed: {resp.text}")
                        
            with tab_sub:
                st.write("### Add New Subject")
                depts = fetch_departments()
                if not depts:
                    st.warning("Please create a Department first.")
                else:
                    dept_options = {d["name"]: d["id"] for d in depts}
                    sel_dept = st.selectbox("Assign to Department", list(dept_options.keys()), key="sub_dept")
                    sub_name = st.text_input("Subject Name")
                    sub_code = st.text_input("Subject Code (e.g. CS101)")
                    sub_sem = st.number_input("Semester", min_value=1, max_value=8, value=1, key="sub_sem")
                    if st.button("Create Subject", key="btn_sub"):
                        payload = {"name": sub_name, "code": sub_code, "semester": sub_sem, "department_id": dept_options[sel_dept]}
                        resp = requests.post(f"{API_URL}/subjects/", headers=get_headers(), json=payload)
                        if resp.status_code == 200:
                            st.success(f"Subject '{sub_name}' created!")
                        else:
                            st.error(f"Failed: {resp.text}")
                            
            with tab_sec:
                st.write("### Add New Class Section")
                depts = fetch_departments()
                if not depts:
                    st.warning("Please create a Department first.")
                else:
                    dept_options = {d["name"]: d["id"] for d in depts}
                    sel_dept = st.selectbox("Assign to Department", list(dept_options.keys()), key="sec_dept")
                    sec_name = st.text_input("Section Name (e.g. III IT A)")
                    sec_sem = st.number_input("Semester", min_value=1, max_value=8, value=1, key="sec_sem")
                    if st.button("Create Section", key="btn_sec"):
                        payload = {"name": sec_name, "semester": sec_sem, "department_id": dept_options[sel_dept]}
                        resp = requests.post(f"{API_URL}/sections/", headers=get_headers(), json=payload)
                        if resp.status_code == 200:
                            st.success(f"Section '{sec_name}' created!")
                        else:
                            st.error(f"Failed: {resp.text}")
        
    elif choice == "Upload PDF":
        st.subheader("Upload Subject PDF")
        if st.session_state.role != "Professor":
            st.error("Only Professors can upload syllabus PDFs.")
        else:
            subjects = fetch_subjects()
            subject_options = {s["name"]: s["id"] for s in subjects} if subjects else {}
            
            if not subject_options:
                st.warning("No subjects available.")
            else:
                sel_subject = st.selectbox("Select Subject", list(subject_options.keys()))
                unit = st.number_input("Unit Number", min_value=1, max_value=5, value=1)
                uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
                
                if st.button("Upload and Process"):
                    if uploaded_file is not None:
                        sub_id = subject_options[sel_subject]
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                        data = {"subject_id": sub_id, "unit": unit}
                        with st.spinner("Uploading and analyzing PDF..."):
                            resp = requests.post(f"{API_URL}/pdf/upload", headers=get_headers(), data=data, files=files)
                            if resp.status_code == 200:
                                st.success("PDF uploaded and RAG processing completed successfully!")
                            else:
                                st.error(f"Failed to upload: {resp.text}")
                    else:
                        st.error("Please select a file.")
        
    elif choice == "Generate Questions":
        st.subheader("Generate Questions with AI")
        if st.session_state.role != "Professor":
            st.error("Only Professors can generate questions.")
        else:
            subjects = fetch_subjects()
            subject_options = {s["name"]: s["id"] for s in subjects} if subjects else {}
            
            if subject_options:
                col1, col2 = st.columns(2)
                with col1:
                    sel_subject = st.selectbox("Subject", list(subject_options.keys()))
                    unit = st.number_input("Unit", min_value=1, max_value=5, value=1)
                with col2:
                    marks = st.selectbox("Marks", [2, 16])
                    count = st.number_input("Number of Questions", min_value=1, max_value=20, value=5)
                
                if st.button("Generate"):
                    sub_id = subject_options[sel_subject]
                    params = {
                        "subject_id": sub_id,
                        "unit": unit,
                        "marks": marks,
                        "count": count
                    }
                    with st.spinner("AI is generating questions..."):
                        resp = requests.post(f"{API_URL}/questions/generate", headers=get_headers(), params=params)
                        if resp.status_code == 200:
                            st.success("Questions generated!")
                            st.write(resp.json().get("generated_questions", "No text returned"))
                        else:
                            st.error(f"Generation failed: {resp.text}")
            else:
                st.warning("No subjects found.")
        
    elif choice == "Question Bank":
        st.subheader("Question Bank")
        subjects = fetch_subjects()
        subject_options = {s["name"]: s["id"] for s in subjects} if subjects else {}
        
        if subject_options:
            sel_subject = st.selectbox("Filter by Subject", ["All"] + list(subject_options.keys()))
            
            params = {}
            if sel_subject != "All":
                params["subject_id"] = subject_options[sel_subject]
                
            if st.button("Load Questions"):
                resp = requests.get(f"{API_URL}/questions/bank", headers=get_headers(), params=params)
                if resp.status_code == 200:
                    questions = resp.json()
                    if questions:
                        for q in questions:
                            st.markdown(f"**Unit {q['unit']} | {q['marks']} Marks**")
                            st.write(q["question_text"])
                            st.markdown("---")
                    else:
                        st.info("No questions found in bank.")
                else:
                    st.error("Failed to load questions.")
        
    elif choice == "Generate Paper":
        st.subheader("Generate Full Question Paper")
        subjects = fetch_subjects()
        subject_options = {s["name"]: s["id"] for s in subjects} if subjects else {}
        
        sections = fetch_sections()
        section_options = {s["name"]: s["id"] for s in sections} if sections else {}
        
        if subject_options and section_options:
            col1, col2 = st.columns(2)
            with col1:
                sel_subject = st.selectbox("Select Subject", list(subject_options.keys()))
                exam_type = st.selectbox("Exam Type", ["Internal Assessment 1", "Internal Assessment 2", "Model Exam"])
            with col2:
                sel_section = st.selectbox("Select Class Section", list(section_options.keys()))
                count_2_marks = st.number_input("Number of 2-Mark questions", min_value=1, max_value=50, value=10)
                count_16_marks = st.number_input("Number of 16-Mark questions", min_value=1, max_value=20, value=5)
                
            if st.button("Preview Paper (JSON)"):
                params = {
                    "subject_id": subject_options[sel_subject],
                    "section_id": section_options[sel_section],
                    "exam_type": exam_type,
                    "count_2_marks": count_2_marks,
                    "count_16_marks": count_16_marks
                }
                resp = requests.post(f"{API_URL}/question-paper/generate", headers=get_headers(), params=params)
                if resp.status_code == 200:
                    st.json(resp.json())
                else:
                    st.error(f"Failed to generate: {resp.text}")
                    
            st.write("---")
            st.write("### Export Document")
            col_pdf, col_docx = st.columns(2)
            
            with col_pdf:
                if st.button("Generate PDF Binary"):
                    params = {
                        "subject_id": subject_options[sel_subject],
                        "section_id": section_options[sel_section],
                        "exam_type": exam_type,
                        "count_2_marks": count_2_marks,
                        "count_16_marks": count_16_marks
                    }
                    with st.spinner("Compiling PDF..."):
                        resp = requests.post(f"{API_URL}/question-paper/export-pdf", headers=get_headers(), params=params)
                        if resp.status_code == 200:
                            st.session_state["pdf_ready"] = resp.content
                            st.success("PDF Compiled!")
                        else:
                            st.error(f"Failed: {resp.text}")
                
                if "pdf_ready" in st.session_state:
                    st.download_button("Download PDF", st.session_state["pdf_ready"], file_name="question_paper.pdf", mime="application/pdf")
                    
            with col_docx:
                if st.button("Generate DOCX Binary"):
                    params = {
                        "subject_id": subject_options[sel_subject],
                        "section_id": section_options[sel_section],
                        "exam_type": exam_type,
                        "count_2_marks": count_2_marks,
                        "count_16_marks": count_16_marks
                    }
                    with st.spinner("Compiling DOCX..."):
                        resp = requests.post(f"{API_URL}/question-paper/export-docx", headers=get_headers(), params=params)
                        if resp.status_code == 200:
                            st.session_state["docx_ready"] = resp.content
                            st.success("DOCX Compiled!")
                        else:
                            st.error(f"Failed: {resp.text}")
                            
                if "docx_ready" in st.session_state:
                    st.download_button("Download DOCX", st.session_state["docx_ready"], file_name="question_paper.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        else:
            st.warning("Ensure subjects and sections are available in the database.")
        
    elif choice == "Chatbot":
        st.subheader("AI Agent Chatbot")
        
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
            
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
        if prompt := st.chat_input("Ask the AI Agent to generate questions..."):
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                
            with st.chat_message("assistant"):
                with st.spinner("Agent is thinking..."):
                    payload = {
                        "message": prompt,
                        "history": st.session_state.chat_history[:-1]
                    }
                    resp = requests.post(f"{API_URL}/agent/chat", headers=get_headers(), json=payload)
                    
                    if resp.status_code == 200:
                        reply = resp.json().get("reply", "No response.")
                        st.markdown(reply)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                    else:
                        error_msg = f"Error communicating with agent: {resp.text}"
                        st.error(error_msg)
                        st.session_state.chat_history.append({"role": "assistant", "content": error_msg})
