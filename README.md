# SkillBridge

**Resume-Based Placement Prediction, Skill Gap Analysis & Personalized Project Recommendation System**

SkillBridge is a full-stack career assistance platform that analyzes a student's resume, extracts technical skills, compares them with industry/job-role requirements, identifies skill gaps, predicts placement outcomes, and recommends suitable projects for improving employability.

## Features

- 📄 **Resume Analysis**
  - Upload and analyze resumes.
  - Extract technical skills from resume content.
  - Supports PDF-based resume processing.

- 🔍 **Technical Skill Extraction**
  - Identifies relevant technical skills from resumes.
  - Maps extracted skills to supported job roles.

- 📊 **Skill Gap Analysis**
  - Compares a student's current skills with required skills for a target role.
  - Highlights missing skills that should be learned.

- 🎯 **Placement Prediction**
  - Uses a trained machine learning model to estimate placement likelihood.
  - Uses saved model artifacts for prediction.

- 💡 **Personalized Project Recommendations**
  - Recommends projects based on the student's skills and identified skill gaps.
  - Helps students build practical experience aligned with target roles.

- 🔐 **Authentication**
  - User registration/login.
  - JWT-based authentication.

- 💾 **Local Storage**
  - Application data and generated results are currently stored locally during development.
  - Cloud/database integration can be added in future versions.

## Supported Roles

The application is designed around roles such as:

- Backend Developer
- Frontend Developer
- Data Analyst
- Machine Learning Engineer
- DevOps Engineer

## Technology Stack

### Frontend

- React
- React DOM
- Vite
- Axios
- Mammoth
- PDF.js

### Backend

- Python
- Flask
- Flask-CORS
- Flask-JWT-Extended
- Werkzeug

### Machine Learning & Data Processing

- Pandas
- Scikit-learn
- XGBoost
- Joblib

### Storage

- Local file-based storage
- Local machine learning model artifacts (`.pkl` files)

## Project Structure

```text
SkillBridge/
│
├── app.py
├── career_analysis.py
├── placement_predictor.py
├── project_recommender.py
├── role_requirements.py
├── skill_extractor.py
├── skill_gap.py
├── train_placement_model.py
│
├── requirements.txt
│
├── placement_model.pkl
├── feature_columns.pkl
│
├── datasets/
│
└── frontend/
    ├── src/
    ├── public/
    ├── package.json
    ├── package-lock.json
    └── vite.config.*
```

## Prerequisites

Make sure the following are installed:

- Python 3.x
- Node.js
- npm
- Git

You can verify the installations with:

```bash
python --version
node --version
npm --version
git --version
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/SkillBridge.git
cd SkillBridge
```

### 2. Set up the Python backend

Create a virtual environment:

```bash
python -m venv venv
```

#### Windows PowerShell

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 3. Set up the frontend

Move into the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Then return to the project root when needed:

```bash
cd ..
```

## Running the Application

### Start the Backend

From the project root:

```bash
python app.py
```

The Flask backend should start on:

```text
http://127.0.0.1:5000
```

Keep this terminal running.

### Start the Frontend

Open a second terminal:

```bash
cd frontend
npm run dev
```

Vite will display the local frontend URL in the terminal, typically:

```text
http://localhost:5173
```

Open that URL in your browser.

## Machine Learning Model

SkillBridge uses a trained placement prediction model.

The repository contains saved model artifacts such as:

```text
placement_model.pkl
feature_columns.pkl
```

The application loads these artifacts during prediction rather than retraining the model every time the application starts.

If the model needs to be retrained, use:

```bash
python train_placement_model.py
```

> Only retrain the model when the training workflow and required datasets are available.

## API

The Flask backend exposes REST API endpoints used by the React frontend for functionality such as:

- Authentication
- Resume analysis
- Skill extraction
- Skill gap analysis
- Placement prediction
- Project recommendations

The exact available endpoints can be found in `app.py`.

## Environment Variables

If the project requires environment variables, create a `.env` file in the appropriate directory and add the required values.

**Do not commit secrets, API keys, passwords, or private credentials to GitHub.**

For example:

```text
.env
venv/
__pycache__/
*.pyc
node_modules/
dist/
```

These should normally be included in `.gitignore`.

## GitHub Setup

After verifying that the application works locally:

```bash
git init
git add .
git commit -m "Initial commit"
```

Create a new repository on GitHub, then connect your local project:

```bash
git remote add origin https://github.com/YOUR-USERNAME/SkillBridge.git
git branch -M main
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Important Files

| File | Purpose |
|---|---|
| `app.py` | Main Flask backend/application entry point |
| `skill_extractor.py` | Resume skill extraction |
| `skill_gap.py` | Skill gap calculation |
| `role_requirements.py` | Job-role skill requirements |
| `placement_predictor.py` | Placement prediction logic |
| `project_recommender.py` | Personalized project recommendations |
| `train_placement_model.py` | ML model training |
| `placement_model.pkl` | Trained placement prediction model |
| `feature_columns.pkl` | Model feature information |
| `requirements.txt` | Python dependencies |
| `frontend/package.json` | Frontend dependencies and scripts |

## Future Enhancements

- Add more job roles and industry-specific skill requirements.
- Improve resume parsing and skill extraction.
- Add explainable placement predictions.
- Add more personalized learning recommendations.
- Deploy the frontend and backend to cloud platforms.
- Add a larger and continuously updated job-posting dataset.

## Authors

**Esha Reddy Vangala & Team**

Developed as a full-stack machine learning project focused on helping students understand their career readiness, identify skill gaps, and improve their placement opportunities.

## License

This project is intended for educational and portfolio purposes.
