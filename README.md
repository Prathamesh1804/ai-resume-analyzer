# AI Resume Analyzer

A Streamlit application that accepts a resume (PDF, DOCX, or TXT), extracts its text, and uses Groq-hosted LLM inference with Pydantic structured outputs to extract candidate details and evaluate alignment with a configured AI/ML Engineer Intern job description.

## Features

- Upload PDF, DOCX, and TXT resumes
- Extract text from uploaded documents
- LLM-based candidate information extraction
- Pydantic validation of structured candidate data
- Resume-to-job-description comparison
- Match score, matched skills, missing skills, and preliminary decision
- Downloadable JSON screening report

## Project structure

```text
ai-resume-analyzer/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

### 1. Create and activate a virtual environment

Windows:

```bash
python -m venv .venv
.venv\\Scripts\\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Groq API key

Copy `.env.example` to `.env` and add your API key:

```env
GROQ_API_KEY=your_actual_groq_api_key
```

Never commit `.env` or expose your API key in GitHub.

### 4. Run the application

```bash
streamlit run app.py
```

Streamlit will open the application in your browser.

## Workflow

1. Upload a resume.
2. The application extracts text from the file.
3. Stage 1 uses the LLM to extract candidate information into the `Candidate` Pydantic schema.
4. Stage 2 compares the candidate information with the configured job description and returns an `Evaluation`.
5. The dashboard displays the match score, matched/missing skills, and preliminary screening result.

## Important notes

- Scanned/image-only PDFs may not contain extractable text. OCR is not included in this version.
- The uploaded resume text is sent to Groq for processing. Do not upload resumes without appropriate permission.
- The result is an AI-generated preliminary screening aid, not a hiring decision.
- Review extracted information and scores before relying on them.
