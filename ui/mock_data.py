"""
Mock Data & Sample Fixtures for SmartHire AI
Provides realistic sample data for UI rendering before model integration.
Integrated with the Python & Pandas Resume Matching Engine (Phase 8).
"""

from datetime import datetime, timedelta
from utils.matching_engine import (
    calculate_weighted_match_score,
    extract_missing_keywords,
    MATCHING_ENGINE_DISCLAIMER,
)

DEFAULT_MOCK_HISTORY = [
    {
        "id": "RES-101",
        "candidate_name": "Sravya N.",
        "file_name": "Sravya_AI_Engineer_Resume.pdf",
        "file_size": "248.5 KB",
        "target_role": "Senior AI / Agentic Systems Engineer",
        "match_score": 88,
        "status": "Completed",
        "date": (datetime.now() - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M"),
    },
    {
        "id": "RES-102",
        "candidate_name": "Alex Morgan",
        "file_name": "alex_morgan_resume.docx",
        "file_size": "112.3 KB",
        "target_role": "Machine Learning Engineer",
        "match_score": 76,
        "status": "Completed",
        "date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M"),
    },
    {
        "id": "RES-103",
        "candidate_name": "Priya Sharma",
        "file_name": "priya_sharma_cv.pdf",
        "file_size": "320.1 KB",
        "target_role": "Data Scientist (NLP)",
        "match_score": 92,
        "status": "Reviewed",
        "date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d %H:%M"),
    },
    {
        "id": "RES-104",
        "candidate_name": "David Chen",
        "file_name": "David_Chen_TechResume.pdf",
        "file_size": "180.4 KB",
        "target_role": "Full Stack AI Developer",
        "match_score": 64,
        "status": "Action Needed",
        "date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
    },
]

# Calculate canonical matching report for the default analysis fixture
_default_resume_text = (
    "Candidate Sravya N. has 4+ years of hands-on experience in Python, PyTorch, "
    "Machine Learning, NLP, CrewAI multi-agent systems, LangChain, Pandas, "
    "Streamlit, and Docker containerization."
)
_default_matching_report = calculate_weighted_match_score(
    candidate_skills=[
        "Python", "PyTorch", "Machine Learning", "NLP",
        "CrewAI", "LangChain", "Pandas", "Streamlit", "Docker"
    ],
    mandatory_skills=[
        "Python", "Machine Learning", "CrewAI", "Docker", "PyTorch"
    ],
    preferred_skills=[
        "Kubernetes", "MLflow", "AWS", "Streamlit"
    ],
    full_resume_text=_default_resume_text,
    mandatory_weight=0.70,
    preferred_weight=0.30,
    partial_credit_ratio=0.50,
)

DEFAULT_CURRENT_ANALYSIS = {
    "id": "RES-101",
    "candidate_name": "Sravya N.",
    "file_name": "Sravya_AI_Engineer_Resume.pdf",
    "file_size": "248.5 KB",
    "target_role": "Senior AI / Agentic Systems Engineer",
    "match_score": int(round(_default_matching_report.final_score)),
    "mandatory_score": _default_matching_report.mandatory_score,
    "preferred_score": _default_matching_report.preferred_score,
    "mandatory_weight": _default_matching_report.mandatory_weight,
    "preferred_weight": _default_matching_report.preferred_weight,
    "formula_explanation": _default_matching_report.formula_explanation,
    "disclaimer": _default_matching_report.disclaimer,
    "breakdown_df": _default_matching_report.breakdown_df,
    "match_grade": "Strong Candidate" if _default_matching_report.final_score >= 80 else "Moderate Match",
    "status": "Completed",
    "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "job_description_snippet": "We are seeking a Senior AI Engineer to design and deploy autonomous multi-agent pipelines using local and open-source models, LangChain/CrewAI, and modern Python stacks...",
    "matching_skills": _default_matching_report.exact_matches,
    "partial_matches": _default_matching_report.partial_matches,
    "missing_skills": _default_matching_report.missing_mandatory_skills + _default_matching_report.missing_preferred_skills,
    "missing_mandatory_skills": _default_matching_report.missing_mandatory_skills,
    "missing_preferred_skills": _default_matching_report.missing_preferred_skills,
    "candidate_profile": {
        "candidate_name": "Sravya N.",
        "contact_info": "sravya@example.com | GitHub: github.com/sravya | LinkedIn: in/sravya-ai",
        "education": [
            "B.Tech in Computer Science & Engineering (Specialization in AI & Data Science) - First Class with Distinction (2024)"
        ],
        "work_experience": [
            "AI Engineering Intern - Autonomous Systems Lab (Engineered multi-agent reasoning loops and local Ollama pipelines)",
            "Software Developer Intern - CloudScale Solutions (Developed Python backend services and structured document extraction)"
        ],
        "technical_skills": [
            "Python", "CrewAI", "LangChain", "PyTorch", "NLP", "Pandas", "Streamlit", "Docker", "Git"
        ],
        "soft_skills": [
            "Analytical Thinking", "Autonomous Task Execution", "Technical Documentation", "Cross-Functional Collaboration"
        ],
        "projects": [
            "SmartHire AI: 5-agent resume evaluation pipeline with local Ollama Llama 3.2 and zero cloud token dependencies",
            "Local Document RAG Assistant: Privacy-first vector retrieval system with semantic reranking"
        ],
        "certifications": [
            "DeepLearning.AI: Multi-Agent Systems with CrewAI",
            "Meta Certified Python Developer"
        ]
    },
    "job_requirements": {
        "target_role": "Senior AI / Agentic Systems Engineer",
        "required_skills": [
            "Python", "Machine Learning", "CrewAI", "Docker", "PyTorch"
        ],
        "preferred_skills": [
            "Kubernetes", "MLflow", "AWS / Cloud AI", "Streamlit"
        ],
        "experience_requirements": "3+ years of experience in Python, PyTorch/TensorFlow, and Machine Learning workflows",
        "qualifications": "Degree in Computer Science, Artificial Intelligence, Data Science, or related engineering discipline",
        "core_responsibilities": [
            "Architect, build, and deploy production multi-agent systems using CrewAI, LangChain, and Python.",
            "Integrate open-source local LLMs (e.g. Llama 3.2, Mistral) via Ollama and vLLM with deterministic schemas.",
            "Implement robust RAG pipelines with vector databases and structured semantic extraction.",
            "Establish automated evaluation benchmarks, guardrails, and telemetry for agent workflows."
        ]
    },
    "resume_strengths": [
        "Demonstrated hands-on expertise building multi-agent AI workflows and autonomous reasoning loops.",
        "Solid foundations in Computer Science with focus on Artificial Intelligence and Data Science.",
        "Clear showcase of production-ready projects including SmartHire AI and AI Study Planner.",
        "Effective use of local model pipelines ensuring data privacy and zero cloud token dependencies.",
    ],
    "resume_weaknesses": [
        "Project bullet points lack quantifiable impact metrics (e.g. latency improvement %, cost reductions).",
        "Resume lacks explicit mention of container orchestration (Kubernetes) or production cluster management.",
        "Absence of formal MLOps pipeline tooling (MLflow, experiment lineage, model registry).",
        "Professional summary could be more sharply tailored to target agentic system engineering roles.",
    ],
    "missing_keywords": [
        "Kubernetes", "MLflow", "AWS", "CI/CD", "Vector Database", "MLOps", "Microservices"
    ],
    "improvement_recommendations": [
        "Quantify business and engineering impact in bullet points (e.g., 'Reduced candidate screening latency by 45%').",
        "Highlight experience with MLOps pipelines, model versioning, and CI/CD for agentic deployments.",
        "Add explicit architectural highlights regarding memory management, token optimization, and guardrails.",
        "Include active GitHub repository links and deployment URLs directly in the header section.",
    ],
    "professional_summary_suggestions": [
        "Results-driven AI & Software Engineer with 4+ years of experience designing and deploying autonomous multi-agent pipelines with Python, CrewAI, and local LLMs (Llama 3.2). Proven ability to deliver production-ready agentic architectures with 100% data privacy and zero cloud token dependencies.",
        "AI Systems Engineer specializing in modern agentic architectures, RAG systems, and local model inference. Passionate about architecting production-ready workflows with high test coverage and transparent performance benchmarks.",
    ],
    "project_description_suggestions": [
        {
            "project_name": "SmartHire AI / Multi-Agent Resume Analyzer",
            "original_bullet": "Built a multi-agent system using CrewAI and Ollama to analyze resumes against job descriptions.",
            "improved_bullet": "Architected a 5-agent autonomous evaluation pipeline with CrewAI and local Ollama (Llama 3.2), reducing candidate screening time by 45% while achieving 100% offline data privacy.",
            "formula_applied": "Accomplished 5-agent pipeline [X] as measured by 45% screening reduction [Y], by orchestrating CrewAI and local Ollama [Z]."
        },
        {
            "project_name": "Autonomous Ingestion & Matching Engine",
            "original_bullet": "Created scripts to extract and process PDF/DOCX documents and compute matching scores.",
            "improved_bullet": "Engineered a fault-tolerant document ingestion engine supporting PDF/DOCX extraction with OCR fallback and deterministic 70/30 weighted scoring, ensuring zero hallucinations.",
            "formula_applied": "Engineered fault-tolerant ingestion [X] as measured by deterministic scoring and OCR fallback [Y], by designing PyPDF/Pandas parsing [Z]."
        }
    ],
    "career_recommendations": {
        "skills_to_learn": [
            {
                "skill": "MLflow & Experiment Tracking",
                "priority": "High Priority",
                "timeframe": "1-2 Weeks",
                "description": "Essential for tracking prompts, agent runs, model versions, and evaluation metrics in enterprise environments.",
                "suggested_resource": "Official MLflow tutorials and hands-on LLM tracking documentation."
            },
            {
                "skill": "Kubernetes & KServe / vLLM",
                "priority": "High Priority",
                "timeframe": "3-4 Weeks",
                "description": "Learn container orchestration to scale local LLM inference engines (like Ollama and vLLM) in production clusters.",
                "suggested_resource": "Kubernetes for Developers (CKAD guide) and KServe inference docs."
            },
            {
                "skill": "Cloud AI Gateways (AWS SageMaker / GCP)",
                "priority": "Medium Priority",
                "timeframe": "2-3 Weeks",
                "description": "Expand hybrid capabilities by integrating local agent logic with managed enterprise cloud infrastructure.",
                "suggested_resource": "AWS SageMaker immersion day labs and GCP Vertex AI pipelines."
            },
        ],
        "suggested_projects": [
            {
                "title": "Autonomous MLOps Agent with Automated CI/CD",
                "description": "Build an agentic pipeline that automatically triggers unit tests on prompt changes, measures hallucination metrics, and packages services with Docker.",
                "difficulty": "Intermediate",
                "tech_stack": ["Docker", "MLflow", "GitHub Actions", "Python"],
                "implementation_steps": [
                    "Containerize the application with multi-stage Docker builds.",
                    "Configure automated GitHub Actions for unit and regression testing.",
                    "Track evaluation metrics and prompt runs using MLflow tracking server."
                ]
            },
            {
                "title": "High-Throughput Local Agent Benchmark Suite",
                "description": "Benchmark multi-agent throughput and token latency across quantized Llama 3.2 variants under simulated concurrent user requests.",
                "difficulty": "Advanced",
                "tech_stack": ["CrewAI", "Ollama", "vLLM", "Streamlit", "Pandas"],
                "implementation_steps": [
                    "Set up parallel worker queues and simulate 50+ concurrent requests.",
                    "Measure TTFT, memory saturation, and token throughput across quantized models.",
                    "Build an interactive Streamlit analytics view with Pandas breakdowns."
                ]
            },
        ],
        "technical_interview_questions": [
            {
                "category": "Multi-Agent Architecture",
                "question": "How do you manage agent hallucinations and ensure deterministic output schema when relying on small local models like Llama 3.2 1B/3B?",
                "talking_points": "Pydantic structured outputs, system prompts, guardrails, and validation retries.",
                "expected_depth": "Candidate should contrast free-form text generation with strict JSON/Pydantic structured outputs."
            },
            {
                "category": "Inter-Agent Communication",
                "question": "Explain the difference between sequential task context passing and hierarchical delegation in CrewAI. What are the performance trade-offs?",
                "talking_points": "Context window saturation, latency, supervisor overhead, and error compounding.",
                "expected_depth": "Candidate should demonstrate awareness of memory constraints when running small local LLMs."
            },
            {
                "category": "System Scalability & MLOps",
                "question": "If your resume analyzer needs to process 1,000 resumes concurrently without cloud APIs, how would you architect the worker queue and GPU scheduling?",
                "talking_points": "Task queues (Celery/RabbitMQ), Ollama/vLLM batching, worker pools, and memory constraints.",
                "expected_depth": "Candidate should acknowledge their current learning trajectory while explaining solid distributed design principles."
            }
        ],
        "hr_interview_questions": [
            {
                "category": "Technical Trade-Offs & Pragmatism",
                "question": "Tell me about a time you had to choose between a bleeding-edge technology and a proven, simpler solution. How did you decide?",
                "star_guide": "S: Project context. T: Technical decision. A: Trade-off analysis (privacy, latency, dependencies). R: Reliable outcome delivered on schedule."
            },
            {
                "category": "Handling Ambiguity & Rapid Upskilling",
                "question": "When tasked with using a framework or tool you have never used before, what is your approach to becoming productive quickly?",
                "star_guide": "S: Tool unfamiliarity. T: Fast ramp-up requirement. A: Reading official documentation, building a minimal proof-of-concept, writing tests. R: Successful integration."
            },
            {
                "category": "Engineering Rigor & Ownership",
                "question": "Describe a situation where an unexpected bug or edge case appeared in production or testing. How did you diagnose and resolve it?",
                "star_guide": "S: System failure or edge case. T: RCA and stabilization. A: Isolating the failing input, writing regression tests, applying fix. R: Zero recurrence."
            }
        ],
        "interview_preparation": [
            {
                "category": "Agent Architecture",
                "question": "How do you manage agent hallucinations and ensure deterministic output schema when relying on small local models like Llama 3.2 1B/3B?",
                "key_focus": "Pydantic structured outputs, system prompts, guardrails, and validation retries.",
            },
            {
                "category": "Inter-Agent Communication",
                "question": "Explain the difference between sequential task context passing and hierarchical delegation in CrewAI. What are the performance trade-offs?",
                "key_focus": "Context window saturation, latency, supervisor overhead, and error compounding.",
            },
            {
                "category": "System Scalability",
                "question": "If your resume analyzer needs to process 1,000 resumes concurrently without cloud APIs, how would you architect the worker queue and GPU scheduling?",
                "key_focus": "Task queues (Celery/RabbitMQ), Ollama/vLLM batching, worker pools, and memory constraints.",
            },
        ],
        "final_hiring_recommendation": "Strong Hire",
    },
}


def create_mock_analysis_from_input(
    candidate_name: str,
    file_name: str,
    file_size_bytes: int,
    job_description: str,
    resume_text: str = "",
) -> dict:
    """
    Generates a realistic analysis record dynamically using the Python & Pandas
    Resume Matching Engine.
    """
    size_kb = round(file_size_bytes / 1024, 1)
    size_str = f"{size_kb} KB" if size_kb < 1024 else f"{round(size_kb / 1024, 2)} MB"

    jd_lower = job_description.lower()
    res_lower = resume_text.lower() if resume_text else ""

    # Potential skills pool
    all_potential_skills = [
        "python", "crewai", "langchain", "machine learning", "deep learning",
        "nlp", "pytorch", "tensorflow", "docker", "kubernetes", "mlflow",
        "aws", "fastapi", "pandas", "streamlit", "sql", "git"
    ]

    # Detect skills mentioned in Job Description
    detected_jd_skills = [s.title() for s in all_potential_skills if s in jd_lower]
    if not detected_jd_skills:
        detected_jd_skills = ["Python", "Machine Learning", "CrewAI", "Docker", "PyTorch"]

    # Split into Mandatory (first 60%) and Preferred (remaining 40%)
    split_idx = max(1, int(len(detected_jd_skills) * 0.6))
    mandatory_skills = detected_jd_skills[:split_idx]
    preferred_skills = detected_jd_skills[split_idx:]
    if not preferred_skills:
        preferred_skills = ["Kubernetes", "MLflow"]
    elif "kubernetes" not in [s.lower() for s in detected_jd_skills]:
        preferred_skills.append("Kubernetes")

    # Detect candidate skills evidenced in resume text
    if res_lower:
        candidate_skills = [s.title() for s in all_potential_skills if s in res_lower]
        if not candidate_skills:
            candidate_skills = ["Python", "Pandas", "Streamlit", "Git"]
    else:
        candidate_skills = ["Python", "CrewAI", "Machine Learning", "Pandas", "Streamlit", "Docker"]

    # Execute Matching Engine
    report = calculate_weighted_match_score(
        candidate_skills=candidate_skills,
        mandatory_skills=mandatory_skills,
        preferred_skills=preferred_skills,
        full_resume_text=resume_text or " ".join(candidate_skills),
        job_description=job_description,
        mandatory_weight=0.70,
        preferred_weight=0.30,
        partial_credit_ratio=0.50,
    )

    missing_kw = report.missing_keywords or extract_missing_keywords(resume_text or " ".join(candidate_skills), job_description)
    missing_all = report.missing_mandatory_skills + report.missing_preferred_skills

    score = int(round(report.final_score))
    grade = "Strong Candidate" if score >= 80 else ("Moderate Match" if score >= 70 else "Needs Development")
    analysis_id = f"RES-{datetime.now().strftime('%M%S')}"

    # Build dynamic roadmap from missing skills
    dynamic_roadmap = []
    for idx, skill in enumerate(missing_all[:3] if missing_all else ["Kubernetes", "MLflow"], 1):
        dynamic_roadmap.append({
            "skill": skill,
            "priority": "High Priority" if idx == 1 else "Medium Priority",
            "timeframe": f"{idx * 2} Weeks",
            "description": f"Master core syntax and practical workflows of {skill} to bridge required role qualifications.",
            "suggested_resource": f"Official {skill} tutorials and community best practices."
        })

    # Build dynamic project descriptions using Google XYZ formula
    dynamic_project_suggestions = [
        {
            "project_name": "Multi-Agent Workflow Engine",
            "original_bullet": f"Built application using {candidate_skills[0]} to analyze input data.",
            "improved_bullet": f"Architected a scalable pipeline using {candidate_skills[0]} and {candidate_skills[1] if len(candidate_skills) > 1 else 'Python'}, reducing latency by 40% while maintaining 100% data fidelity.",
            "formula_applied": "Accomplished scalable pipeline [X] as measured by 40% latency reduction [Y], by leveraging target stack [Z]."
        },
        {
            "project_name": "Data Processing & Optimization Module",
            "original_bullet": "Created scripts to clean and transform datasets for matching.",
            "improved_bullet": "Engineered an automated data transformation and parsing engine with Pandas, increasing parsing throughput by 3x across 500+ documents.",
            "formula_applied": "Engineered automated engine [X] as measured by 3x throughput increase [Y], by designing Pandas workflows [Z]."
        }
    ]

    return {
        "id": analysis_id,
        "candidate_name": candidate_name or "Applicant",
        "file_name": file_name,
        "file_size": size_str,
        "target_role": "Target Role Evaluated",
        "match_score": score,
        "mandatory_score": report.mandatory_score,
        "preferred_score": report.preferred_score,
        "mandatory_weight": report.mandatory_weight,
        "preferred_weight": report.preferred_weight,
        "formula_explanation": report.formula_explanation,
        "disclaimer": report.disclaimer,
        "breakdown_df": report.breakdown_df,
        "match_grade": grade,
        "status": "Completed",
        "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "job_description_snippet": (job_description[:180] + "...") if len(job_description) > 180 else job_description,
        # Profile & Job Requirements
        "candidate_profile": {
            "candidate_name": candidate_name or "Applicant",
            "contact_info": "Extracted from uploaded document",
            "education": [
                "B.Tech / Bachelor's in Computer Science or related quantitative field"
            ],
            "work_experience": [
                f"Demonstrated hands-on experience in software development and {candidate_skills[0] if candidate_skills else 'Python'} applications."
            ],
            "technical_skills": candidate_skills,
            "soft_skills": [
                "Problem Solving", "Independent Learning", "Software Architecture"
            ],
            "projects": [
                f"Production {candidate_skills[0] if candidate_skills else 'Python'} Project: End-to-end implementation with high performance.",
                "Data Extraction & Analysis Pipeline: Structured parsing and validation workflows."
            ],
            "certifications": [
                "Verified Coursework & Development Credentials"
            ]
        },
        "job_requirements": {
            "target_role": "Target Role Evaluated",
            "required_skills": mandatory_skills,
            "preferred_skills": preferred_skills,
            "experience_requirements": "3+ years professional experience in domain",
            "qualifications": "Degree in Computer Science, Engineering, or related technical discipline",
            "core_responsibilities": [
                f"Design, build, and deploy software systems utilizing {', '.join(mandatory_skills[:3])}.",
                "Collaborate across engineering teams to ensure maintainability, testing, and documentation.",
                "Troubleshoot edge cases and implement automated evaluation benchmarks."
            ]
        },
        # 13 Required Items
        "resume_strengths": [
            f"Demonstrated proficiency in {', '.join(report.exact_matches[:3]) if report.exact_matches else candidate_skills[0]} aligned with job requirements.",
            "Strong software craftsmanship in Python and modern open-source toolchains.",
            "Demonstrated ability to structure and deliver interactive applications.",
            "Clear technical trajectory with hands-on project deliverables.",
        ],
        "resume_weaknesses": [
            "Project bullet points lack quantifiable business metrics (e.g., latency %, throughput, cost saved).",
            f"Candidate profile does not explicitly demonstrate hands-on experience with {missing_all[0] if missing_all else 'Kubernetes'}.",
            "Professional summary is brief and could more sharply emphasize target role qualifications.",
            "Missing explicit mentions of production monitoring and telemetry practices.",
        ],
        "matching_skills": report.exact_matches if report.exact_matches else candidate_skills[:4],
        "missing_skills": missing_all,
        "missing_mandatory_skills": report.missing_mandatory_skills,
        "missing_preferred_skills": report.missing_preferred_skills,
        "partial_matches": report.partial_matches,
        "missing_keywords": missing_kw,
        "improvement_recommendations": [
            "Quantify key accomplishments with measurable engineering metrics.",
            f"Integrate missing industry keywords ({', '.join(missing_kw[:3]) if missing_kw else 'Docker, Kubernetes'}) into experience sections.",
            "Apply the Google XYZ formula to elevate project bullet points.",
            "Explicitly list cloud certifications or production deployment environments.",
        ],
        "professional_summary_suggestions": [
            f"Results-driven AI & Software Engineer with hands-on expertise building scalable applications using {', '.join(candidate_skills[:2])}. Experienced in end-to-end implementation, structured parsing, and reliable backend delivery.",
            "Software Engineer specializing in modern AI architectures and data pipelines. Passionate about architecting production-ready workflows with high test coverage and transparent performance benchmarks.",
        ],
        "project_description_suggestions": dynamic_project_suggestions,
        "career_recommendations": {
            "skills_to_learn": dynamic_roadmap,
            "suggested_projects": DEFAULT_CURRENT_ANALYSIS["career_recommendations"]["suggested_projects"],
            "technical_interview_questions": DEFAULT_CURRENT_ANALYSIS["career_recommendations"]["technical_interview_questions"],
            "hr_interview_questions": DEFAULT_CURRENT_ANALYSIS["career_recommendations"]["hr_interview_questions"],
            "interview_preparation": DEFAULT_CURRENT_ANALYSIS["career_recommendations"]["interview_preparation"],
            "final_hiring_recommendation": "Strong Hire" if score >= 80 else ("Potential Hire" if score >= 65 else "Not a Fit at Present"),
        },
    }
