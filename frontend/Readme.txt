Markdown
# TalentTrail AI Document Validation System

A fully offline, local-AI-powered document validation pipeline that uses `gemma2:2b` and PyMuPDF4LLM to audit documents against structural reference templates.

## Prerequisites

* **Python 3.10+**
* **Node.js**
* **Ollama** (Must be installed locally to run the AI engine)
* **Docker & Docker Compose** (For future production deployment)

---

## Local Development: First-Time Setup

### 1. Initialize the Local AI
The validation engine relies on Ollama to run the `gemma2:2b` model locally.

* **Step 1:** Download and install the Ollama application for your operating system from [ollama.com/download](https://ollama.com/download).
* **Step 2:** Launch the Ollama application. Ensure it is actively running in the background (an icon will appear in your system tray or menu bar).
* **Step 3:** Open a new terminal and pull the required AI model by running:
  ```bash
  ollama run gemma2:2b
Step 4: The system will download the model weights (approximately 1.6GB). Once the download finishes and you see a >>> prompt, the model is successfully installed. Type /bye and press Enter to exit the prompt.

2. Backend Setup (FastAPI)
Open a terminal and navigate to the backend folder:

Bash
cd backend
Create and activate a virtual environment:

Bash
python -m venv venv

# For Windows:
source venv/Scripts/activate
# For Mac/Linux:
source venv/bin/activate
Install the required Python packages:

Bash
pip install -r requirements.txt
Start the backend server:

Bash
uvicorn app:app --reload
Backend API and Interactive Docs: http://127.0.0.1:8000/docs

3. Frontend Setup (React)
Open a new terminal and navigate to the frontend directory:

Bash
cd frontend
Install the Node modules:

Bash
npm install
Start the application:

Bash
npm run dev
Frontend UI: http://localhost:5173

Running the Project Locally (Daily Usage)
Every time you want to run the project, ensure these three components are active:

Ollama Engine: Ensure the Ollama app is open/running in the background.

Backend Terminal: Navigate to backend, run source venv/Scripts/activate, then uvicorn app:app --reload.

Frontend Terminal: Navigate to frontend, then run npm run dev.