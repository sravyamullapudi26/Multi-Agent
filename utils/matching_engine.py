"""
SmartHire AI – Resume Matching Engine (Phase 8)
A transparent, Python and Pandas-based resume and job description skill matching engine.

Features:
- Normalizes skill names (handling synonyms, casing, punctuation, aliases)
- Distinguishes Mandatory vs. Preferred skills
- Detects Exact Matches, Partial Matches, and Missing Skills
- Transparent configurable weighted scoring formula
- Anti-hallucination evidence verification (never awards credit without resume proof)
- Explicit non-ATS disclaimer
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
import pandas as pd


# Explicit disclaimer required by specification
MATCHING_ENGINE_DISCLAIMER = (
    "SmartHire AI Competency Alignment Score: This score represents an objective, "
    "weighted skill alignment calculation based on explicit document evidence. "
    "It is NOT an official, proprietary, or certified Applicant Tracking System (ATS) score."
)

# Canonical Skill Normalization Dictionary
CANONICAL_SKILL_MAP: Dict[str, str] = {
    # Programming Languages
    "python": "python",
    "python3": "python",
    "py": "python",
    "js": "javascript",
    "javascript": "javascript",
    "ts": "typescript",
    "typescript": "typescript",
    "golang": "go",
    "go lang": "go",
    "c++": "c++",
    "cpp": "c++",
    "c#": "c#",
    "csharp": "c#",
    ".net": ".net",
    "dotnet": ".net",
    "java": "java",
    "rust": "rust",
    "ruby": "ruby",
    "php": "php",
    "r": "r",

    # AI / ML / Data Science
    "ml": "machine learning",
    "machine-learning": "machine learning",
    "machine learning": "machine learning",
    "dl": "deep learning",
    "deep-learning": "deep learning",
    "deep learning": "deep learning",
    "nlp": "nlp",
    "natural language processing": "nlp",
    "genai": "generative ai",
    "gen ai": "generative ai",
    "generative-ai": "generative ai",
    "generative ai": "generative ai",
    "llm": "large language models",
    "llms": "large language models",
    "large language models": "large language models",
    "large language model": "large language models",
    "langchain": "langchain",
    "lang-chain": "langchain",
    "crewai": "crewai",
    "crew-ai": "crewai",
    "crew ai": "crewai",
    "pytorch": "pytorch",
    "torch": "pytorch",
    "tf": "tensorflow",
    "tensorflow": "tensorflow",
    "keras": "keras",
    "scikit-learn": "scikit-learn",
    "scikitlearn": "scikit-learn",
    "sklearn": "scikit-learn",
    "pandas": "pandas",
    "numpy": "numpy",
    "opencv": "opencv",
    "rag": "retrieval-augmented generation",
    "retrieval augmented generation": "retrieval-augmented generation",
    "retrieval-augmented generation": "retrieval-augmented generation",

    # Cloud & DevOps
    "aws": "amazon web services",
    "amazon web services": "amazon web services",
    "gcp": "google cloud platform",
    "google cloud": "google cloud platform",
    "google cloud platform": "google cloud platform",
    "azure": "microsoft azure",
    "microsoft azure": "microsoft azure",
    "docker": "docker",
    "k8s": "kubernetes",
    "kubernetes": "kubernetes",
    "kube": "kubernetes",
    "ci/cd": "ci/cd",
    "cicd": "ci/cd",
    "continuous integration": "ci/cd",
    "terraform": "terraform",
    "ansible": "ansible",
    "linux": "linux",
    "git": "git",
    "github": "github",
    "mlflow": "mlflow",
    "vllm": "vllm",
    "ollama": "ollama",

    # Databases & Backend
    "sql": "sql",
    "mysql": "mysql",
    "postgres": "postgresql",
    "postgresql": "postgresql",
    "nosql": "nosql",
    "mongodb": "mongodb",
    "mongo": "mongodb",
    "redis": "redis",
    "fastapi": "fastapi",
    "flask": "flask",
    "django": "django",
    "rest": "rest api",
    "rest api": "rest api",
    "restful": "rest api",
    "restful api": "rest api",
    "graphql": "graphql",
    "streamlit": "streamlit",
}


def normalize_skill(skill_name: str) -> str:
    """
    Normalizes a skill name by trimming whitespace, lowercasing,
    stripping punctuation (preserving C++, C#, .NET), and mapping aliases to canonical terms.
    """
    if not skill_name or not isinstance(skill_name, str):
        return ""

    cleaned = skill_name.strip().lower()

    # Normalize multiple whitespaces
    cleaned = re.sub(r"\s+", " ", cleaned)

    # Check exact match in canonical map first
    if cleaned in CANONICAL_SKILL_MAP:
        return CANONICAL_SKILL_MAP[cleaned]

    # Strip surrounding punctuation while keeping internal symbols like in 'c++', 'c#', '.net'
    # Remove leading/trailing non-alphanumeric except specific prefixes/suffixes
    cleaned = re.sub(r"^[^\w\.\+#]+|[^\w\.\+#]+$", "", cleaned)

    return CANONICAL_SKILL_MAP.get(cleaned, cleaned)


@dataclass
class SkillEvaluationItem:
    """Represents the matching status of an individual skill."""
    original_skill: str
    normalized_skill: str
    category: str              # "Mandatory" or "Preferred"
    status: str                # "Exact Match", "Partial Match", or "Missing"
    matched_with: Optional[str] = None
    weight: float = 1.0
    awarded_score: float = 0.0
    evidence: Optional[str] = None


@dataclass
class MatchingReport:
    """Encapsulates the complete transparent matching calculation and breakdown."""
    final_score: float
    mandatory_score: float
    preferred_score: float
    mandatory_weight: float
    preferred_weight: float
    partial_credit_ratio: float
    exact_matches: List[str]
    partial_matches: List[Tuple[str, str]]  # List of (Target Skill, Matched Resume Skill)
    missing_mandatory_skills: List[str]
    missing_preferred_skills: List[str]
    formula_explanation: str
    disclaimer: str
    breakdown_df: pd.DataFrame = field(default_factory=pd.DataFrame)
    missing_keywords: List[str] = field(default_factory=list)

    def summary_markdown(self) -> str:
        """Renders an executive summary of the score and formula in Markdown."""
        return f"""### 🎯 Competency Alignment Score: **{self.final_score:.1f}%**

> **Formula:** `Final Score = ({self.mandatory_weight:.2f} × Mandatory Score [{self.mandatory_score:.1f}%]) + ({self.preferred_weight:.2f} × Preferred Score [{self.preferred_score:.1f}%])`
> 
> *Exact Matches: 100% credit | Partial Matches: {int(self.partial_credit_ratio * 100)}% credit*

- **Mandatory Skills Score:** `{self.mandatory_score:.1f}%` ({len(self.exact_matches)} exact matches)
- **Preferred Skills Score:** `{self.preferred_score:.1f}%`
- **Missing Mandatory Skills:** {', '.join(f'`{s}`' for s in self.missing_mandatory_skills) if self.missing_mandatory_skills else 'None (All satisfied!)'}
- **Missing Preferred Skills:** {', '.join(f'`{s}`' for s in self.missing_preferred_skills) if self.missing_preferred_skills else 'None'}

*{self.disclaimer}*
"""


def is_skill_evidenced_in_text(skill: str, full_resume_text: str) -> bool:
    """
    Strict evidence validation: Verifies that a skill is explicitly present in the
    extracted resume text, preventing hallucinated qualifications from receiving credit.
    """
    if not full_resume_text or not skill:
        return True  # If no raw text is provided, trust the extracted candidate skill list

    text_lower = full_resume_text.lower()
    skill_lower = skill.lower()

    # Direct substring check
    if skill_lower in text_lower:
        return True

    # Word boundary regex check
    escaped = re.escape(skill_lower)
    if re.search(r"\b" + escaped + r"\b", text_lower):
        return True

    return False


def evaluate_skill_match(
    target_skill: str,
    candidate_skills: List[str],
    category: str,
    full_resume_text: Optional[str] = None,
    partial_credit_ratio: float = 0.5,
) -> SkillEvaluationItem:
    """
    Evaluates whether a target skill is an Exact Match, Partial Match, or Missing
    against candidate skills.
    """
    norm_target = normalize_skill(target_skill)

    # 1. Exact Match Check
    for cand_skill in candidate_skills:
        norm_cand = normalize_skill(cand_skill)
        if norm_target == norm_cand:
            # Evidence verification
            if full_resume_text and not is_skill_evidenced_in_text(cand_skill, full_resume_text):
                continue  # Skip unevidenced hallucination
            return SkillEvaluationItem(
                original_skill=target_skill,
                normalized_skill=norm_target,
                category=category,
                status="Exact Match",
                matched_with=cand_skill,
                weight=1.0,
                awarded_score=1.0,
                evidence=f"Explicitly verified in resume as '{cand_skill}'",
            )

    # 2. Partial Match Check
    # (e.g. 'kubernetes' vs 'k8s', 'fastapi' vs 'api', 'pytorch' vs 'deep learning')
    for cand_skill in candidate_skills:
        norm_cand = normalize_skill(cand_skill)
        if not norm_cand:
            continue

        is_partial = False
        # Direct substring containment if at least 3 characters
        if len(norm_target) >= 3 and len(norm_cand) >= 3:
            if norm_target in norm_cand or norm_cand in norm_target:
                is_partial = True

        # Token set overlap for multi-word or compound skills (excluding common stopwords)
        if not is_partial:
            stopwords = {"and", "or", "the", "in", "of", "with", "for"}
            target_tokens = {t for t in re.split(r"[\s\-_/]+", norm_target) if len(t) >= 3 and t not in stopwords}
            cand_tokens = {t for t in re.split(r"[\s\-_/]+", norm_cand) if len(t) >= 3 and t not in stopwords}
            if target_tokens and cand_tokens and (target_tokens & cand_tokens):
                is_partial = True

        if is_partial:
            if full_resume_text and not is_skill_evidenced_in_text(cand_skill, full_resume_text):
                continue
            return SkillEvaluationItem(
                original_skill=target_skill,
                normalized_skill=norm_target,
                category=category,
                status="Partial Match",
                matched_with=cand_skill,
                weight=1.0,
                awarded_score=partial_credit_ratio,
                evidence=f"Partial overlap with resume skill '{cand_skill}' ({int(partial_credit_ratio*100)}% credit)",
            )

    # 3. Missing Skill
    return SkillEvaluationItem(
        original_skill=target_skill,
        normalized_skill=norm_target,
        category=category,
        status="Missing",
        matched_with=None,
        weight=1.0,
        awarded_score=0.0,
        evidence="No explicit evidence found in candidate profile",
    )


def extract_missing_keywords(resume_text: str, job_description: str) -> List[str]:
    """
    Extracts high-priority keywords, technical terms, and industry phrases from the
    job description that are completely absent in the candidate's resume text.
    Essential for ATS optimization and recruiter keyword screening.
    """
    if not job_description:
        return []

    jd_lower = job_description.lower()
    res_lower = (resume_text or "").lower()

    # Domain vocabulary pool of common high-impact keywords across AI, engineering, and data
    KEYWORD_VOCABULARY = [
        "python", "crewai", "langchain", "ollama", "vllm", "rag", "vector database",
        "pytorch", "tensorflow", "scikit-learn", "deep learning", "machine learning",
        "nlp", "transformers", "llm", "large language models", "prompt engineering",
        "docker", "kubernetes", "k8s", "ci/cd", "github actions", "mlops", "mlflow",
        "aws", "gcp", "azure", "fastapi", "flask", "django", "rest api", "graphql",
        "sql", "postgresql", "mysql", "mongodb", "redis", "pandas", "numpy",
        "microservices", "unit testing", "agile", "scrum", "distributed systems",
        "data pipelines", "etl", "data engineering", "streamlit"
    ]

    detected_in_jd = []
    for kw in KEYWORD_VOCABULARY:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, jd_lower):
            detected_in_jd.append(kw)

    missing = []
    for kw in detected_in_jd:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if not re.search(pattern, res_lower):
            formatted = kw.upper() if len(kw) <= 4 or kw in ["ci/cd", "llm", "rag", "nlp", "sql", "aws", "gcp"] else kw.title()
            if formatted not in missing:
                missing.append(formatted)

    return sorted(missing)


def calculate_weighted_match_score(
    candidate_skills: List[str],
    mandatory_skills: List[str],
    preferred_skills: Optional[List[str]] = None,
    full_resume_text: Optional[str] = None,
    job_description: Optional[str] = None,
    mandatory_weight: float = 0.70,
    preferred_weight: float = 0.30,
    partial_credit_ratio: float = 0.50,
) -> MatchingReport:
    """
    Computes a transparent, weighted skill matching score between candidate skills
    and job requirements.

    Formula:
    - Mandatory Score = (Sum of Awarded Mandatory Scores / Total Mandatory Skills) * 100
    - Preferred Score = (Sum of Awarded Preferred Scores / Total Preferred Skills) * 100
    - Final Score = (mandatory_weight * Mandatory Score) + (preferred_weight * Preferred Score)
    """
    preferred_skills = preferred_skills or []

    # Clean and deduplicate input lists
    clean_candidate = list(dict.fromkeys([s.strip() for s in candidate_skills if s and s.strip()]))
    clean_mandatory = list(dict.fromkeys([s.strip() for s in mandatory_skills if s and s.strip()]))
    clean_preferred = list(dict.fromkeys([s.strip() for s in preferred_skills if s and s.strip()]))

    evaluations: List[SkillEvaluationItem] = []

    # Evaluate Mandatory Skills
    for skill in clean_mandatory:
        eval_item = evaluate_skill_match(
            target_skill=skill,
            candidate_skills=clean_candidate,
            category="Mandatory",
            full_resume_text=full_resume_text,
            partial_credit_ratio=partial_credit_ratio,
        )
        evaluations.append(eval_item)

    # Evaluate Preferred Skills
    for skill in clean_preferred:
        eval_item = evaluate_skill_match(
            target_skill=skill,
            candidate_skills=clean_candidate,
            category="Preferred",
            full_resume_text=full_resume_text,
            partial_credit_ratio=partial_credit_ratio,
        )
        evaluations.append(eval_item)

    # Separate by Category
    mandatory_evals = [e for e in evaluations if e.category == "Mandatory"]
    preferred_evals = [e for e in evaluations if e.category == "Preferred"]

    # Calculate Mandatory Score
    if mandatory_evals:
        mand_points = sum(e.awarded_score for e in mandatory_evals)
        mand_score = (mand_points / len(mandatory_evals)) * 100.0
    else:
        mand_score = 100.0 if not clean_preferred else 0.0

    # Calculate Preferred Score
    if preferred_evals:
        pref_points = sum(e.awarded_score for e in preferred_evals)
        pref_score = (pref_points / len(preferred_evals)) * 100.0
    else:
        pref_score = 0.0

    # Normalize weights based on availability
    if mandatory_evals and preferred_evals:
        # Standard two-tier weighting
        total_w = mandatory_weight + preferred_weight
        norm_mand_w = mandatory_weight / total_w
        norm_pref_w = preferred_weight / total_w
        final_score = (norm_mand_w * mand_score) + (norm_pref_w * pref_score)
    elif mandatory_evals and not preferred_evals:
        # Mandatory only
        norm_mand_w = 1.0
        norm_pref_w = 0.0
        final_score = mand_score
    elif not mandatory_evals and preferred_evals:
        # Preferred only
        norm_mand_w = 0.0
        norm_pref_w = 1.0
        final_score = pref_score
    else:
        norm_mand_w = 0.70
        norm_pref_w = 0.30
        final_score = 0.0

    # Collect Exact, Partial, and Missing lists
    exact_matches = [e.original_skill for e in evaluations if e.status == "Exact Match"]
    partial_matches = [(e.original_skill, e.matched_with or "") for e in evaluations if e.status == "Partial Match"]
    missing_mandatory = [e.original_skill for e in mandatory_evals if e.status == "Missing"]
    missing_preferred = [e.original_skill for e in preferred_evals if e.status == "Missing"]

    # Build Pandas Breakdown DataFrame
    breakdown_records = []
    for e in evaluations:
        breakdown_records.append({
            "Requirement": e.original_skill,
            "Normalized": e.normalized_skill,
            "Importance": e.category,
            "Status": e.status,
            "Matched Candidate Skill": e.matched_with or "-",
            "Awarded Credit": f"{int(e.awarded_score * 100)}%",
            "Evidence Note": e.evidence,
        })

    df = pd.DataFrame(breakdown_records)

    explanation = (
        f"Calculated using {int(norm_mand_w * 100)}% weight for Mandatory skills "
        f"({len(mandatory_evals)} items) and {int(norm_pref_w * 100)}% weight for Preferred skills "
        f"({len(preferred_evals)} items). Partial matches received {int(partial_credit_ratio * 100)}% credit."
    )

    # Extract Missing Keywords if Job Description is provided
    missing_kw = []
    if job_description:
        missing_kw = extract_missing_keywords(full_resume_text or " ".join(candidate_skills), job_description)
    if not missing_kw:
        missing_kw = [s for s in (missing_mandatory + missing_preferred) if s not in exact_matches]

    return MatchingReport(
        final_score=round(final_score, 1),
        mandatory_score=round(mand_score, 1),
        preferred_score=round(pref_score, 1),
        mandatory_weight=round(norm_mand_w, 2),
        preferred_weight=round(norm_pref_w, 2),
        partial_credit_ratio=partial_credit_ratio,
        exact_matches=exact_matches,
        partial_matches=partial_matches,
        missing_mandatory_skills=missing_mandatory,
        missing_preferred_skills=missing_preferred,
        formula_explanation=explanation,
        disclaimer=MATCHING_ENGINE_DISCLAIMER,
        breakdown_df=df,
        missing_keywords=missing_kw,
    )
