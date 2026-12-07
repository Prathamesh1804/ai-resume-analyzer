# AI Resume Analyzer 🚀

An AI-powered Resume Analyzer that helps candidates evaluate their resumes against job descriptions using Large Language Models (LLMs).

The application uses **Groq API** to generate AI-powered resume insights and helps users understand how well their profiles align with job requirements.

## 🌐 Live Demo

**[Try AI Resume Analyzer](https://ai-resume-analyzer-ehemssecauypoee6tmzkvt.streamlit.app/)**

## ✨ Features

- 📄 **Resume Upload:** Upload your resume directly through the application.
- 🤖 **AI-Powered Analysis:** Analyze resume content using an LLM through Groq API.
- 🎯 **Job Description Matching:** Evaluate resume relevance against a given job description.
- 📊 **Resume Insights:** Generate useful feedback based on the resume analysis.
- ⚡ **Interactive Interface:** Simple and user-friendly interface built with Streamlit.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Groq API | LLM inference |
| Pydantic | Data validation |
| python-dotenv | Environment variable management |
| Git & GitHub | Version control and hosting |

## 📁 Project Structure

```text
ai-resume-analyzer/
│
├── .venv/
├── .env
├── .gitignore
├── app.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Prathamesh1804/ai-resume-analyzer.git
```

### 2. Navigate to the project directory

```bash
cd ai-resume-analyzer
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key required to access Groq models |

**Security:** Never commit your `.env` file or expose your API key in a public repository.

## 🚀 Deployment

The application is deployed using **Streamlit Community Cloud**.

Live Application: https://ai-resume-analyzer-ehemssecauypoee6tmzkvt.streamlit.app/

## 👨‍💻 Author

**Prathamesh Jawale**

- GitHub: [Prathamesh1804](https://github.com/Prathamesh1804)
- LinkedIn: [Prathamesh Jawale](https://www.linkedin.com/in/prathamesh-jawale-43a828328/)

---

⭐ If you find this project useful, consider giving it a star!

**Built with Python, Streamlit, and Generative AI.**
