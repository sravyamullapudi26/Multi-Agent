# 📄 SmartHire AI – Multi-Agent Resume & Career Intelligence System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-0.100%2B-orange.svg)](https://crewai.com)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black.svg?logo=ollama&logoColor=white)](https://ollama.com)
[![Llama 3.2](https://img.shields.io/badge/Model-Llama%203.2%20(1B%2F3B)-purple.svg)](https://ai.meta.com/llama/)
[![100% Offline](https://img.shields.io/badge/Privacy-100%25%20Offline%20%26%20Local-green.svg)](https://github.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**SmartHire AI** is a production-ready, beginner-friendly Multi-Agent recruitment intelligence and career acceleration platform. Built with **CrewAI**, **Streamlit**, and local **Ollama** (`llama3.2` / `llama3.2:1b`), SmartHire AI orchestrates a sequential team of five specialized AI agents to evaluate resumes against target job descriptions, calculate transparent weighted matching scores, identify skill gaps, provide actionable resume revisions (including Google XYZ bullet points), and formulate comprehensive 4-week career roadmaps with technical and behavioral interview preparation.

All inference runs **100% locally** on your machine. No cloud API tokens, no subscriptions, zero external data leakage, and total privacy for sensitive candidate resumes.

---

## 📑 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Specialized AI Agents](#-specialized-ai-agents)
- [CrewAI Sequential Workflow](#-crewai-sequential-workflow)
- [Weighted Matching Engine & Formula](#-weighted-matching-engine--formula)
- [Technology Stack](#-technology-stack)
- [Repository Structure](#-repository-structure)
- [Ollama Installation & Model Setup](#-ollama-installation--model-setup)
- [Application Setup & Launch](#-application-setup--launch)
- [Interactive UI Walkthrough](#-interactive-ui-walkthrough)
- [Sample Data Fixtures](#-sample-data-fixtures)
- [Automated Test Suite](#-automated-test-suite)
- [Deployment Guide (Local vs. Cloud)](#-deployment-guide-local-vs-cloud)
- [Security, Privacy & Non-ATS Disclaimer](#-security-privacy--non-ats-disclaimer)
- [GitHub Repository Setup](#-github-repository-setup)

---

## 🌟 Key Features

1. **Multi-Agent Collaborative Intelligence**: 5 autonomous CrewAI agents collaborate sequentially, each possessing specific domain expertise, defined personas, and strict anti-hallucination guardrails.
2. **100% Local & Privacy-Preserving**: Powered by local Ollama instances. Candidate resumes never leave your local environment or traverse third-party cloud servers.
3. **Multi-Format Document Parsing**: High-fidelity text, table, and metadata extraction from both `.pdf` and `.docx` files with automatic scanned document OCR detection and size validation.
4. **Transparent Weighted Matching Engine**: Mathematical scoring distinguishing **Mandatory (70%)** from **Preferred (30%)** skills with exact and partial match credit, backed by strict evidence verification.
5. **Actionable Resume Enhancements**: Specific suggestions to overhaul weak sections, craft compelling executive summaries, and rewrite project bullets using the **Google XYZ Formula** (`[Accomplished X, measured by Y, by doing Z]`).
6. **Career Advisory & Interview Preparation**: 4-week structured skill-acquisition roadmaps, hands-on portfolio project blueprints targeted at missing skills, and tailored technical and HR interview questions.
7. **Dual-Format Instant Reporting**: Downloadable reports formatted in both **Markdown (`.md`)** and publication-grade **PDF (`.pdf`)** with metadata timestamps and UTF-8 sanitization.
8. **Interactive Streamlit Dashboard**: Clean, responsive 5-page frontend with real-time Ollama status monitoring, live connection test diagnostics, and interactive metric KPIs.

---

## 🏗️ System Architecture

SmartHire AI follows a decoupled, layered architectural design separating presentation, extraction, multi-agent orchestration, scoring logic, and report generation:

```mermaid
flowchart TD
    subgraph UI["Streamlit Web Interface (5 Pages)"]
        Home["1. Home Dashboard\n(Metrics & History)"]
        Analyzer["2. Resume Analyzer\n(Upload & JD Input)"]
        Results["3. Analysis Results\n(Score & Review)"]
        Career["4. Career Recommendations\n(Roadmap & Q&A)"]
        History["5. Analysis History\n(Audit & Downloads)"]
    end

    subgraph INGESTION["Document Processing (utils/resume_extractor.py)"]
        Upload[("Resume File\nPDF / DOCX")] --> Extractor["Resume Extractor Engine"]
        Extractor -->|Validate| Rules{"File Rules Check\n<= 10MB, Valid Ext"}
        Rules -->|Pass| PDF["PyPDF Engine\nPage Text & OCR Check"]
        Rules -->|Pass| DOCX["python-docx Engine\nParagraphs & Tables"]
        Rules -->|Fail| ErrMsg["Helpful Error Message"]
    end

    subgraph CREW["Multi-Agent Orchestration (crew/resume_crew.py)"]
        Ollama[("Ollama Local LLM\nllama3.2 / llama3.2:1b")]
        A1["Agent 1: Resume Parser"]
        A2["Agent 2: JD Analyzer"]
        A3["Agent 3: Skill Matcher"]
        A4["Agent 4: Resume Reviewer"]
        A5["Agent 5: Career Advisor"]

        A1 -->|Candidate Profile| A3
        A2 -->|Job Requirements| A3
        A1 -->|Candidate Profile| A4
        A3 -->|Skill Match Report| A4
        A1 -->|Candidate Profile| A5
        A2 -->|Job Requirements| A5
        A3 -->|Skill Match Report| A5
        Ollama -.-> A1
        Ollama -.-> A2
        Ollama -.-> A3
        Ollama -.-> A4
        Ollama -.-> A5
    end

    subgraph ENGINE["Deterministic Scoring (utils/matching_engine.py)"]
        MatchingEngine["Weighted Matching Engine\n- Canonical Skill Map\n- Evidence Verification\n- 70/30 Mandatory vs Preferred"]
    end

    subgraph REPORTS["Dual-Format Reporting (reports/report_generator.py)"]
        MD_Gen["Markdown Report Generator"]
        PDF_Gen["FPDF2 PDF Report Generator\n(Sanitized Fonts & Layout)"]
    end

    Analyzer --> Ingestion
    Ingestion --> CREW
    CREW --> MatchingEngine
    MatchingEngine --> Results
    CREW --> Career
    Results & Career --> REPORTS
    REPORTS --> History
```

---

## 🤖 Specialized AI Agents

SmartHire AI utilizes five distinct agents defined in [`agents/resume_agents.py`](agents/resume_agents.py). Each agent is configured with `verbose=False`, `allow_delegation=False`, and explicit anti-hallucination instructions:

| Agent | Role | Goal | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **Agent 1** | **Resume Parser** | Extract structured candidate profiles with strict ground truth fidelity. | Parses contact information, education, technical skills, soft skills, work experience, projects, and certifications. *Zero fabrication allowed.* |
| **Agent 2** | **Job Description Analyzer** | Break down job descriptions into categorized requirements. | Extracts core responsibilities, distinguishes mandatory qualifications from preferred bonuses, and identifies required experience levels. |
| **Agent 3** | **Skill Matching Agent** | Cross-reference candidate credentials against job requirements. | Evaluates skills into Exact Matches, Partial Matches, and Missing Skills with explicit textual evidence cited for every match. |
| **Agent 4** | **Resume Reviewer** | Deliver critical editorial feedback and actionable bullet revisions. | Identifies weak sections, missing keywords, suggests impactful executive summaries, and transforms project bullets using the Google XYZ formula. |
| **Agent 5** | **Career Advisor** | Formulate career acceleration strategies and interview preparation. | Constructs 4-week skill-acquisition roadmaps, designs gap-targeted portfolio projects, and drafts 5 technical and 5 behavioral HR interview questions. |

---

## 🔄 CrewAI Sequential Workflow

The agents are orchestrated sequentially via `Process.sequential` inside [`crew/resume_crew.py`](crew/resume_crew.py). Tasks pass structured outputs down the pipeline using CrewAI's `context` parameters:

```
[Extracted Resume Text] ────► Task 1: Resume Parsing (Agent 1)
                                   │
                                   ├─────────────────────────────────────────┐
                                   ▼                                         ▼
[Target Job Description] ──► Task 2: JD Analysis (Agent 2)                   │
                                   │                                         │
                                   ├───────────────────┐                     │
                                   ▼                   ▼                     │
                             Task 3: Skill Match  Task 4: Resume Review     │
                                 (Agent 3)            (Agent 4)              │
                                   │                       ▲                 │
                                   ├───────────────────────┘                 │
                                   ▼                                         │
                             Task 5: Career Advice (Agent 5) ◄───────────────┘
                                   │
                                   ▼
                       [Synthesized Comprehensive Report]
```

### Strict Anti-Hallucination Guardrails
To prevent generative models from inventing degrees, certifications, or work experience:
- Agents are explicitly instructed: *"Only extract facts directly present in the text. Never infer or invent skills without textual evidence."*
- Pydantic models validate all structured outputs ([`tasks/resume_tasks.py`](tasks/resume_tasks.py)).
- The Matching Engine independently audits LLM claims by verifying that each matched skill actually appears in the raw resume text.

---

## ⚖️ Weighted Matching Engine & Formula

Unlike naive keyword counters, the SmartHire AI matching engine ([`utils/matching_engine.py`](utils/matching_engine.py)) employs a transparent, two-tier weighted formula:

### 1. Mathematical Scoring Formula

$$\text{Overall Score} = \left( \frac{\text{Mandatory Credit}}{\text{Total Mandatory Skills}} \times 70 \right) + \left( \frac{\text{Preferred Credit}}{\text{Total Preferred Skills}} \times 30 \right)$$

Where:
- **Exact Match** = $1.0\text{ point}$
- **Partial Match** = $0.5\text{ points}$ (e.g., candidate knows Flask/Django when FastAPI is requested)
- **Missing Skill** = $0.0\text{ points}$

*Edge Case Handling*: If a job description lists no preferred skills, mandatory skills account for 100% of the score. If no required skills are found, scoring defaults to neutral or equal weighting.

### 2. Canonical Skill Normalization
A canonical dictionary maps synonyms, abbreviations, and casing variations to unified identifiers (e.g., `k8s` $\rightarrow$ `kubernetes`, `react.js` $\rightarrow$ `react`, `postgres` $\rightarrow$ `postgresql`, `aws ec2` $\rightarrow$ `aws`).

### 3. Non-ATS Compliance Notice
The system transparently displays:
> *"Match scores and skill comparisons are algorithmic estimates generated for consultative guidance and career development. They do not constitute an official Applicant Tracking System (ATS) screening score."*

---

## 💻 Technology Stack

| Layer | Component | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | `3.10+` | Core programming language |
| **Multi-Agent** | [CrewAI](https://crewai.com) | `>=0.100.0` | Agent roles, goals, tasks, and sequential pipeline |
| **Local LLM** | [Ollama](https://ollama.com) | `>=0.3.0` | Local model server with OpenAI-compatible API |
| **LLM Model** | Meta Llama 3.2 | `1B` or `3B` | Local language model inference |
| **Frontend UI** | [Streamlit](https://streamlit.io) | `>=1.35.0` | Responsive multi-page web dashboard |
| **Document I/O** | PyPDF | `>=4.0.0` | Text & page extraction from PDF documents |
| **Document I/O** | python-docx | `>=1.1.0` | Paragraph & table extraction from Word files |
| **Data Analysis** | Pandas | `>=2.0.0` | Tabular data matrices and skill score calculations |
| **PDF Reporting** | fpdf2 | `>=2.8.0` | Vector PDF report generation with UTF-8 support |
| **Validation** | Pydantic | `>=2.0.0` | Structured agent output schemas |
| **Environment** | python-dotenv | `>=1.0.0` | Secure `.env` configuration management |

---

## 📁 Repository Structure

```
SmartHire_AI/
├── app.py                      # Main Streamlit web application entrypoint
├── requirements.txt            # Production dependencies
├── .env.example                # Environment configuration template
├── .env                        # Active local configuration (git-ignored)
├── .gitignore                  # Excludes venv, cached files, uploads, and reports
├── README.md                   # Comprehensive project documentation
│
├── agents/                     # Specialized AI Agent definitions
│   ├── __init__.py
│   └── resume_agents.py        # 5 CrewAI agents (Parser, JD, Matcher, Reviewer, Advisor)
│
├── tasks/                      # CrewAI Task definitions & Pydantic schemas
│   ├── __init__.py
│   └── resume_tasks.py         # 5 sequential analysis tasks with structured contracts
│
├── crew/                       # Multi-agent assembly & execution pipeline
│   ├── __init__.py
│   └── resume_crew.py          # Sequential Crew runner & output synthesis
│
├── utils/                      # Core business logic & utility modules
│   ├── __init__.py
│   ├── config.py               # Shared CrewAI LLM configuration
│   ├── ollama_manager.py       # Health checks, model diagnostics, and connection tests
│   ├── resume_extractor.py     # Robust PDF & DOCX extraction with OCR detection
│   └── matching_engine.py      # 70/30 weighted scoring & canonical skill mapping
│
├── reports/                    # Generated analysis reports
│   ├── .gitkeep
│   └── report_generator.py     # Decoupled Markdown & FPDF2 PDF export engine
│
├── ui/                         # Streamlit presentation components (5 Pages)
│   ├── __init__.py
│   ├── home.py                 # Home Dashboard (KPI metrics, historical overview)
│   ├── analyzer.py             # Resume Analyzer (File upload, JD input, live status)
│   ├── results.py              # Analysis Results (Match score, skills matrix, review)
│   ├── career.py               # Career Recommendations (4-week roadmap, Q&A)
│   ├── history.py              # Analysis History (Saved audits, report downloads)
│   └── mock_data.py            # Initial demonstration data & default state
│
├── uploads/                    # Sample fixtures & temporary upload storage
│   ├── .gitkeep
│   ├── sample_fictional_resume.pdf   # Pre-built test PDF resume
│   ├── sample_fictional_resume.docx  # Pre-built test Word resume
│   ├── sample_fictional_resume.txt   # Plain text version for quick copy-pasting
│   └── sample_job_description.txt    # Target Senior AI/Full-Stack job description
│
└── tests/                      # Comprehensive unit and integration test suite
    ├── __init__.py
    ├── run_all_tests.py        # Automated test runner across all modules
    ├── test_extractor.py       # Tests for PDF, DOCX, and scanned document detection
    ├── test_ui.py              # Tests for Streamlit UI component contracts
    ├── test_ollama.py          # Tests for Ollama connectivity & model discovery
    ├── test_agents.py          # Tests for 5 CrewAI agent configurations
    ├── test_tasks.py           # Tests for task dependencies & Pydantic models
    ├── test_crew.py            # Tests for multi-agent sequential orchestration
    ├── test_matching_engine.py # Tests for 70/30 scoring & normalization
    ├── test_phase9_analysis.py # Tests for 13 analysis & recommendation sections
    └── test_phase10_reports.py # Tests for PDF/MD report generation & privacy isolation
```

---

## 🦙 Ollama Installation & Model Setup

SmartHire AI runs completely offline using [Ollama](https://ollama.com).

### 1. Download & Install Ollama
- **Windows**: Download from [ollama.com/download/windows](https://ollama.com/download/windows) and run the installer.
- **macOS**: Download from [ollama.com/download/mac](https://ollama.com/download/mac) or install via Homebrew: `brew install ollama`.
- **Linux**: Run the official installation script:
  ```bash
  curl -fsSL https://ollama.com/install.sh | sh
  ```

### 2. Pull the Recommended Model
SmartHire AI is optimized for Meta's **Llama 3.2** family:

- **For lightweight machines or quick testing (8GB RAM)**:
  ```bash
  ollama pull llama3.2:1b
  ```
- **For standard development machines (16GB+ RAM / GPU)**:
  ```bash
  ollama pull llama3.2
  ```

### 3. Verify Ollama Service
Check that the model downloaded successfully:
```bash
ollama list
```
Verify the service is running and accessible:
```bash
curl http://localhost:11434
# Expected output: "Ollama is running"
```

---

## 🚀 Application Setup & Launch

Follow these steps to set up and run SmartHire AI locally:

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/Multi-Agent-Resume-Analyzer.git
cd Multi-Agent-Resume-Analyzer/SmartHire_AI
```

### 2. Create and Activate a Virtual Environment

#### **Windows (PowerShell)**:
```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

#### **macOS / Linux**:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the template configuration file:
```bash
cp .env.example .env
```
Open `.env` and verify your model configuration:
```env
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=llama3.2:1b
```
*(Set `OLLAMA_MODEL=llama3.2` if you downloaded the 3B model.)*

### 5. Launch the Streamlit Application
```bash
streamlit run app.py
```
The application will automatically open in your default browser at `http://localhost:8501`.

---

## 🖥️ Interactive UI Walkthrough

SmartHire AI features a 5-page interface:

```
┌────────────────────────────────────────────────────────────────────────┐
│  📄 SmartHire AI – Multi-Agent Recruitment & Career Intelligence       │
├─────────────────┬──────────────────────────────────────────────────────┤
│ 📊 Home         │  [Total Analyzed: 18]   [Avg Match: 76.4%]           │
│ 📄 Analyzer     │                                                      │
│ 📈 Results      │  Recent Activity:                                    │
│ 🎯 Career       │  • Alex Morgan   — Senior AI Engineer   (Score: 84%) │
│ 📜 History      │  • Jordan Lee    — Full Stack Dev       (Score: 72%) │
│ ─────────────── │  • Sam Rivera    — Data Scientist       (Score: 68%) │
│ ⚙️ LLM Status   │                                                      │
│ 🟢 Connected    │  [Quick Action: Launch Resume Analyzer ➔]            │
└─────────────────┴──────────────────────────────────────────────────────┘
```

### Page Breakdown:
1. **Home Dashboard**: Displays overview KPI metric cards (Total Analyzed, Average Match Score, Recommendations Generated) and a recent analysis audit table.
2. **Resume Analyzer**: Supports drag-and-drop file upload (`.pdf`, `.docx`), displays file name and size, provides a collapsible extracted text preview, includes a target job description input area, and features a one-click **"Analyze Resume with AI Crew"** action button.
3. **Analysis Results**: Shows a visual score gauge, categorized skill badges (Matching, Missing, Partial), candidate profile summary, job requirements breakdown, resume strengths/weaknesses, and Google XYZ project enhancements.
4. **Career Recommendations**: Presents a 4-week structured skill acquisition roadmap, 3 targeted portfolio projects to bridge skill gaps, and 5 technical + 5 HR interview preparation questions.
5. **Analysis History**: Provides an audit trail of previous analyses with timestamps, scores, and instant one-click download buttons for **Markdown (`.md`)** and **PDF (`.pdf`)** reports.

---

## 📂 Sample Data Fixtures

SmartHire AI includes realistic fictional sample data located in [`uploads/`](uploads/):

- [`uploads/sample_fictional_resume.pdf`](uploads/sample_fictional_resume.pdf): Formatted 2-page candidate resume for *Alex Morgan* (Senior Full-Stack & AI Systems Engineer).
- [`uploads/sample_fictional_resume.docx`](uploads/sample_fictional_resume.docx): Word document version.
- [`uploads/sample_fictional_resume.txt`](uploads/sample_fictional_resume.txt): Plain text version.
- [`uploads/sample_job_description.txt`](uploads/sample_job_description.txt): Target job posting from *CloudScale Innovations* for a *Senior AI & Full-Stack Solutions Engineer*.

### Quick Test Snippet:
To test the system immediately without uploading files, copy and paste the contents of `sample_fictional_resume.txt` and `sample_job_description.txt` directly into the Resume Analyzer page!

---

## 🧪 Automated Test Suite

SmartHire AI includes a comprehensive regression test suite with **over 50 unit and integration tests** covering all modules.

To execute the entire test suite in a single command:
```bash
python tests/run_all_tests.py
```

### Test Suite Coverage:
| Test Suite | Module Tested | Test Cases | Scope |
| :--- | :--- | :---: | :--- |
| `test_extractor.py` | `utils/resume_extractor.py` | 9 | PDF/DOCX parsing, empty files, corrupt files, OCR detection, size limit |
| `test_ui.py` | `ui/` & `app.py` | 3 | Page navigation dictionary, session state keys, mock data schemas |
| `test_ollama.py` | `utils/ollama_manager.py` | 6 | LLM health check, model discovery, error messaging, fallback handling |
| `test_agents.py` | `agents/resume_agents.py` | 6 | 5 agent configurations, roles, goals, no-delegation rule |
| `test_tasks.py` | `tasks/resume_tasks.py` | 7 | Sequential task order, context dependencies, Pydantic validation |
| `test_crew.py` | `crew/resume_crew.py` | 3 | Crew assembly, input validation, end-to-end execution pipeline |
| `test_matching_engine.py` | `utils/matching_engine.py` | 9 | Normalization, 70/30 formula, partial matches, anti-hallucination guardrail |
| `test_phase9_analysis.py` | Phase 9 Integration | 6 | 13 analysis items, Google XYZ formula, missing keywords, Pydantic models |
| `test_phase10_reports.py` | `reports/report_generator.py` | 5 | Markdown export, PDF export with fpdf2, UTF-8 sanitization, privacy isolation |

---

## ☁️ Deployment Guide (Local vs. Cloud)

> [!IMPORTANT]
> **Cloud Deployment Notice**: SmartHire AI uses a local Ollama LLM by default. Do not deploy this application to standard serverless or free-tier cloud platforms (e.g., standard Streamlit Community Cloud) without configuring an accessible, external LLM inference endpoint.

### Option 1: Local Deployment (Recommended)
This is the default, zero-cost, 100% private setup:
- Run Ollama locally on your machine (`ollama serve`).
- Run Streamlit in your Python virtual environment (`streamlit run app.py`).
- Communications occur over local IPC / `localhost:11434`.

---

### Option 2: Containerized Docker Deployment
To package SmartHire AI as a reproducible container connected to Ollama:

#### `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### `docker-compose.yml`:
```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: smarthire_ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_models:/root/.ollama
    # If using NVIDIA GPU, uncomment the deploy section:
    # deploy:
    #   resources:
    #     reservations:
    #       devices:
    #         - driver: nvidia
    #           count: all
    #           capabilities: [gpu]

  smarthire_app:
    build: .
    container_name: smarthire_web
    ports:
      - "8501:8501"
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434/v1
      - OLLAMA_MODEL=llama3.2:1b
    depends_on:
      - ollama

volumes:
  ollama_models:
```

---

### Option 3: Cloud Deployment (Streamlit Community Cloud / Cloud Run + Remote Inference)
If deploying the frontend to the cloud while keeping the LLM separate:
1. **Host Ollama / vLLM on a GPU Instance**: Deploy Ollama or vLLM to a dedicated GPU host (e.g., RunPod, AWS EC2 G4dn, GCP Compute Engine with T4/L4 GPU).
2. **Expose Secure Inference Endpoint**: Protect the endpoint using a reverse proxy with TLS and an API key.
3. **Configure Streamlit Cloud Secrets**: In your Streamlit Cloud app settings, add:
   ```toml
   [env]
   OLLAMA_BASE_URL = "https://your-gpu-endpoint.example.com/v1"
   OLLAMA_MODEL = "llama3.2"
   ```

---

## 🔒 Security, Privacy & Non-ATS Disclaimer

### Privacy & Data Protection
- **Zero Cloud Leakage**: Unlike systems built on proprietary APIs, candidate resumes analyzed with SmartHire AI are processed strictly on the local machine and are never retained by third-party vendors.
- **In-Memory Session Isolation**: Uploaded files and generated reports are held in Streamlit's ephemeral `st.session_state` and exported as in-memory binary streams. No candidate data is permanently written to disk or exposed to other sessions.
- **Strict `.gitignore` Enforcement**: Environment credentials (`.env`), user uploads (`uploads/*`), and generated reports (`reports/*`) are excluded from version control by default.

### Non-ATS Compliance Disclaimer
SmartHire AI is designed as an educational, career advisory, and talent intelligence assistant:
- It provides consultative matching feedback and recommendations based on explicit textual evidence.
- It is **not** an official vendor ATS (Applicant Tracking System), does not calculate proprietary automated reject scores, and should not be used as the sole determinant for employment decisions.

---

## 🐙 GitHub Repository Setup

To initialize and push SmartHire AI to your personal GitHub portfolio:

```bash
# 1. Initialize git repository
git init

# 2. Verify git status and ensure .env and venv are ignored
git status

# 3. Add tracked project files
git add .

# 4. Commit with a descriptive message
git commit -m "feat: complete SmartHire AI multi-agent resume analyzer"

# 5. Rename branch to main
git branch -M main

# 6. Add your remote GitHub repository
git remote add origin https://github.com/<your-username>/Multi-Agent-Resume-Analyzer.git

# 7. Push to GitHub
git push -u origin main
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 💡 Acknowledgements & Credits

- [CrewAI](https://github.com/joaomdmoura/crewAI) — Autonomous multi-agent orchestration framework.
- [Ollama](https://github.com/ollama/ollama) — Local large language model runtime.
- [Meta AI](https://ai.meta.com/llama/) — Llama 3.2 open-weights models.
- [Streamlit](https://streamlit.io/) — Python interactive web application framework.
- [fpdf2](https://github.com/py-pdf/fpdf2) — Modern PDF generation engine for Python.
