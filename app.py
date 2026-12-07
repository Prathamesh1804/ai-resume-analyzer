import json
import os
from typing import List

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, ValidationError, ConfigDict
from pypdf import PdfReader
from docx import Document

# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------
load_dotenv()

MODEL = "openai/gpt-oss-20b"

DEFAULT_JOB_DESCRIPTION = """
Role: AI/ML Engineer Intern

Required Skills:
- Python
- NumPy
- Pandas
- Scikit-learn
- Machine Learning
- SQL
- NLP
- Git and GitHub

Preferred Skills:
- TensorFlow or PyTorch
- Generative AI and LLMs
- LangChain
- RAG
- FastAPI
- Streamlit
"""


# ---------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------
class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    email: str
    skills: List[str]
    experience: str
    education: str


class Evaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    match_percentage: float
    matched_skills: List[str]
    missing_skills: List[str]
    decision: str
    reason: str


# ---------------------------------------------------------
# Resume text extraction
# ---------------------------------------------------------
def extract_resume_text(uploaded_file) -> str:
    """Extract text from an uploaded PDF, DOCX, or TXT file."""
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)

    elif file_name.endswith(".docx"):
        document = Document(uploaded_file)
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)

        # Resume templates often store information in tables.
        for table in document.tables:
            for row in table.rows:
                text += "\n" + " | ".join(cell.text for cell in row.cells)

    elif file_name.endswith(".txt"):
        text = uploaded_file.getvalue().decode("utf-8", errors="ignore")

    else:
        raise ValueError(
            "Unsupported file type. Please upload PDF, DOCX, or TXT.")

    text = text.strip()
    if not text:
        raise ValueError(
            "No readable text was found. If this is a scanned PDF, run OCR on it "
            "or upload a text-based PDF/DOCX file."
        )

    return text


# ---------------------------------------------------------
# Stage 1: Candidate information extraction
# ---------------------------------------------------------
def extract_candidate(
    client: Groq,
    resume_text: str,
    job_description: str,
) -> Candidate:
    schema = Candidate.model_json_schema()

    system_prompt = f"""
You are an AI-powered Resume Screening and Information Extraction Assistant.

JOB DESCRIPTION:
{job_description}

Your task is to carefully analyze the candidate's resume
and extract relevant information.

Extract the following information:
1. name
2. email
3. skills
4. experience
5. education

RULES:
- Extract information only from the candidate's resume.
- Identify technical and job-related skills explicitly mentioned.
- Include relevant internship, project and work experience.
- Include educational qualifications such as degree,
  institution, CGPA and graduation year when available.
- Do not invent or assume missing information.
- If any information is unavailable, return an empty
  string for text fields or an empty list for skills.
- Focus on information relevant to the supplied job description,
  but do not omit other explicitly stated technical skills.
- Do not calculate match percentage at this stage.
- Do not identify matched or missing skills at this stage.
- Do not make an acceptance or rejection decision.
- Return valid JSON only.
- Follow the provided Pydantic schema exactly.

EXPECTED OUTPUT SCHEMA:
{schema}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": resume_text},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "candidate_extraction",
                "strict": True,
                "schema": schema}
        } ,
        max_completion_tokens=4096,
        reasoning_effort="low"
    )

    candidate_json = response.choices[0].message.content
    return Candidate.model_validate_json(candidate_json)


# ---------------------------------------------------------
# Stage 2: Resume evaluation
# ---------------------------------------------------------
def evaluate_candidate(
    client: Groq,
    candidate: Candidate,
    job_description: str,
) -> Evaluation:
    evaluation_schema = Evaluation.model_json_schema()
    candidate_json = candidate.model_dump_json(indent=2)

    analysis_prompt = f"""
Evaluate the following candidate against the supplied job description.

JOB DESCRIPTION:
{job_description}

CANDIDATE INFORMATION (JSON):
{candidate_json}

TASK:
1. Identify the required and preferred skills from the supplied job description.
2. Compare the candidate's qualifications with those requirements.
3. Identify matched skills and missing required skills.
4. Calculate an overall match percentage using the evaluation
   criteria defined in the system instructions.
5. Provide a short, evidence-based explanation of the result.

SELECTION DECISION:
- Match percentage >= 70: Accepted
- Match percentage < 70: Rejected

Return the evaluation in the exact JSON format specified
in the system instructions.
"""

    analysis_system_prompt = f"""
You are an AI-powered Resume Evaluation and Screening Assistant.

Your responsibility is to evaluate a candidate's qualifications
by comparing their resume information with the CURRENT job description.

EVALUATION CRITERIA:

1. Required Skills (50%)
   - Identify mandatory/required skills from the supplied job description.
   - Give greater importance to mandatory requirements.
   - Give credit only for skills supported by candidate information.

2. Relevant Experience and Projects (25%)
   - Evaluate internships, projects and work experience relevant
     to the supplied job description.

3. Educational Qualifications (15%)
   - Evaluate the candidate's educational background against
     the education requirements, if specified in the job description.
   - Do not assume a specific degree is required if it is not stated.

4. Preferred Skills (10%)
   - Identify preferred or optional skills from the supplied job description.
   - Give credit when these skills are present.
   - Do not treat preferred skills as mandatory.

EVALUATION INSTRUCTIONS:
- Derive the skills and qualifications to evaluate from the CURRENT
  job description supplied in the user message.
- Do not use skills from any previous or default job description
  unless they also appear in the current job description.
- Do not assume a skill is required unless supported by the job description.
- Evaluate the candidate only against the current job description.
- Identify matched skills and missing required skills.
- List missing preferred skills separately only when useful and clearly
  distinguish them from missing mandatory skills in the reason.
- Calculate a match percentage between 0 and 100.
- Use the specified evaluation weights.
- Consider practical project and internship evidence.
- Do not invent skills, qualifications or experience.
- Use only information provided in the candidate JSON.
- Give credit only for skills supported by resume evidence.
- Do not penalize candidates for missing optional skills as though
  they were mandatory.
- Consider only job-related qualifications.
- Never use age, gender, caste, religion or other sensitive
  personal attributes in evaluation.

SELECTION RULES:
- Match percentage >= 70: Accepted
- Match percentage < 70: Rejected

The decision is a preliminary screening recommendation,
not a final hiring decision.

OUTPUT RULES:
- Return valid JSON only.
- Follow the Pydantic schema exactly.
- Match percentage must be numeric and between 0 and 100.
- Keep the reason concise and objective.
- Do not include Markdown or additional explanations.

EXPECTED OUTPUT SCHEMA:
{evaluation_schema}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": analysis_system_prompt},
            {"role": "user", "content": analysis_prompt},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "candidate_extraction",
                "strict": True,
                "schema": evaluation_schema}
        } ,
        max_completion_tokens=4096,
        reasoning_effort="low"
    )

    result_json = response.choices[0].message.content
    return Evaluation.model_validate_json(result_json)


# ---------------------------------------------------------
# Streamlit frontend
# ---------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
)

st.title("📄 AI Resume Analyzer")
st.caption("LLM-powered resume information extraction and job-fit screening")

with st.sidebar:
    st.header("About this project")
    st.write(
        "Upload a resume and compare it against a recruiter-provided "
        "job description."
    )
    st.divider()
    st.subheader("Evaluation weights")
    st.write("- Required skills: 50%")
    st.write("- Experience and projects: 25%")
    st.write("- Education: 15%")
    st.write("- Preferred skills: 10%")
    st.caption(
        "A score of 70% or higher receives an 'Accepted' preliminary result."
    )

# Recruiter-provided job description
st.subheader("1. Enter Job Description")
job_description = st.text_area(
    "Paste the job description here",
    value=DEFAULT_JOB_DESCRIPTION,
    height=250,
    placeholder=(
        "Enter the job role, required skills, preferred skills "
        "and qualifications..."
    ),
)

# Resume upload
st.subheader("2. Upload Resume")
uploaded_file = st.file_uploader(
    "Choose a resume",
    type=["pdf", "docx", "txt"],
    help="Supported formats: PDF, DOCX and TXT.",
)

if uploaded_file:
    st.success(f"Uploaded: {uploaded_file.name}")

if st.button("Analyze Resume", type="primary", use_container_width=True):
    if not job_description.strip():
        st.error("Please enter a job description.")
        st.stop()

    if uploaded_file is None:
        st.error("Please upload a resume before starting the analysis.")
        st.stop()

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error(
            "GROQ_API_KEY was not found. Add it to your .env file "
            "in the project directory and restart the app."
        )
        st.stop()

    try:
        with st.spinner("Extracting resume text..."):
            resume_text = extract_resume_text(uploaded_file)

        with st.expander("View extracted resume text"):
            st.text_area(
                "Extracted text",
                value=resume_text,
                height=250,
                disabled=True,
            )

        client = Groq(api_key=api_key)

        with st.spinner("Stage 1/2: Extracting candidate information..."):
            candidate = extract_candidate(
                client,
                resume_text,
                job_description,
            )

        with st.spinner(
            "Stage 2/2: Evaluating resume against the supplied job description..."
        ):
            evaluation = evaluate_candidate(
                client,
                candidate,
                job_description,
            )

        # Preserve the original 70% decision threshold.
        decision = (
            "Accepted"
            if evaluation.match_percentage >= 70
            else "Rejected"
        )

        # Save the latest analysis in Streamlit session state.
        st.session_state["candidate"] = candidate.model_dump()
        st.session_state["evaluation"] = evaluation.model_dump()
        st.session_state["decision"] = decision
        st.session_state["resume_name"] = uploaded_file.name
        st.session_state["analyzed_job_description"] = job_description

        st.success("Resume analysis completed.")

    except (ValueError, ValidationError) as error:
        st.error(f"Could not process the resume: {error}")
    except Exception as error:
        st.error(f"An error occurred while analyzing the resume: {error}")


# ---------------------------------------------------------
# Display screening report
# ---------------------------------------------------------
if "evaluation" in st.session_state:
    candidate_data = st.session_state["candidate"]
    evaluation_data = st.session_state["evaluation"]
    decision = st.session_state["decision"]

    st.divider()
    st.header("3. Resume Screening Report")

    st.caption(
        f"Evaluated against: {st.session_state.get('analyzed_job_description', '')[:180]}"
    )

    score_col, decision_col = st.columns(2)
    with score_col:
        st.metric(
            "Resume Match Score",
            f"{evaluation_data['match_percentage']:.1f}%",
        )
    with decision_col:
        st.metric("Preliminary Screening Result", decision)

    score = max(
        0.0,
        min(1.0, float(evaluation_data["match_percentage"]) / 100),
    )
    st.progress(score)

    st.subheader("Candidate Details")
    left, right = st.columns(2)
    with left:
        st.write(f"**Name:** {candidate_data['name'] or 'Not found'}")
        st.write(f"**Email:** {candidate_data['email'] or 'Not found'}")
    with right:
        st.write(
            f"**Education:** {candidate_data['education'] or 'Not found'}")
        st.write(
            f"**Experience:** {candidate_data['experience'] or 'Not found'}")

    st.subheader("Extracted Skills")
    if candidate_data["skills"]:
        st.write(" · ".join(candidate_data["skills"]))
    else:
        st.info("No skills were extracted.")

    matched_col, missing_col = st.columns(2)

    with matched_col:
        st.subheader("✅ Matched Skills")
        if evaluation_data["matched_skills"]:
            for skill in evaluation_data["matched_skills"]:
                st.markdown(f"- {skill}")
        else:
            st.write("No matched skills returned.")

    with missing_col:
        st.subheader("⚠️ Missing Skills")
        if evaluation_data["missing_skills"]:
            for skill in evaluation_data["missing_skills"]:
                st.markdown(f"- {skill}")
        else:
            st.write("No missing skills returned.")

    st.subheader("Evaluation Summary")
    st.write(evaluation_data["reason"])

    report = {
        "resume_file": st.session_state.get("resume_name", ""),
        "job_description": st.session_state.get(
            "analyzed_job_description", ""
        ),
        "candidate": candidate_data,
        "evaluation": evaluation_data,
        "final_decision": decision,
    }

    st.download_button(
        "Download analysis report (JSON)",
        data=json.dumps(report, indent=2),
        file_name="resume_analysis_report.json",
        mime="application/json",
    )

st.divider()
st.caption(
    "Note: This tool provides an AI-generated preliminary screening result. "
    "It should support, not replace, human review. Resume content is sent to "
    "the configured Groq API for processing."
)
