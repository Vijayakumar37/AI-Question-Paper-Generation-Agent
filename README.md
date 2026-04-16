<div align="center">
  <h1>🎓 AI Question Paper Generation Agent</h1>
  <p>An intelligent, full-stack Academic Paper Generation system designed for Universities.</p>

  <!-- Badges -->
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI"></a>
  <a href="https://streamlit.io"><img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white" alt="Streamlit"></a>
  <a href="https://www.sqlite.org"><img src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite"></a>
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
</div>

<br/>

Built with FastAPI, Streamlit, LangGraph, and Groq LLM (LLama-3.1-8B), this project allows Professors and HODs to securely upload syllabus PDFs and automatically compile question papers tailored to exact Subject constraints.

## ✨ Key Features
- 🔒 **Role-Based Access Control**: Secure JWT login/registration flows for HODs and Professors.
- ⚙️ **HOD Configuration Dashboard**: Allows creating and assigning new academic Departments, Subjects, and Sections.
- 📚 **PDF Syllabus RAG Pipeline**: Professors upload Syllabus PDFs which are automatically chunked and indexed using LangChain and ChromaDB.
- 🤖 **AI Agent Chatbot**: A LangGraph conversational agent handles complex requests (e.g., *"Generate 5 two-mark questions for Unit 3"*).
- 📝 **Question Paper Compilation**: Extracts generated RAG questions into a polished, randomized format fitting exact required counts (e.g., 10 2-marks, 5 16-marks).
- 📄 **Dynamic Export**: Utilizes `ReportLab` and `python-docx` to immediately convert JSON papers into physical academic documents (PDF & DOCX).
- 🎨 **Modern UI Styling**: Custom-implemented interactive Streamlit CSS styling ("Neon Gaming Theme").

---

## 🚀 Quickstart & Installation

### 1. Requirements
Ensure you have Python 3.10+ installed.

```bash
git clone <repository-url>
cd ai_question_paper_agent

# Create a Virtual Environment
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate
# OR Activate it (Mac/Linux)
source venv/bin/activate

# Install the dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root project directory:
```env
GROQ_API_KEY=your_actual_groq_api_key_here
```
*(Optionally change the `SECRET_KEY` in `app/core/security.py` for JWT signing).*

### 3. Run the Backend API (FastAPI)
The FastAPI backend runs on port `8000`. You can start it using Uvicorn:

```bash
uvicorn app.main:app --reload
```
You can view the full Swagger documentation by visiting http://localhost:8000/docs.

### 4. Run the Web Dashboard (Streamlit)
Open a new terminal session, activate your Virtual Environment again, and run the Streamlit frontend.

```bash
streamlit run dashboard/app.py
```
The application will launch in your browser at http://localhost:8501. 

---

## 🛠️ Usage Workflow
1. Navigate to the `Register` tab. Create a new user account and set the Role to **HOD**.
2. Log in with the HOD account via the `Login` tab.
3. Use the `HOD Config` sidebar pane to create at least one **Department**, **Subject**, and **Class Section**.
4. Log out, register an account with the Role **Professor**, and navigate to `Upload PDF` to add knowledge to ChromaDB!

---

## 💻 Tech Stack
- **Web App / UI**: Streamlit 
- **Backend API**: FastAPI, SQLAlchemy, SQLite natively built
- **LLM AI Models**: Groq Cloud (`llama-3.1-8b-instant`), HuggingFace Embeddings
- **Orchestration**: LangChain, LangGraph StateMachines
- **Vector Database**: Chroma DB

---

*This repository is ready to be cloned and built locally. Remember to add your own API keys to the `.env`!*
