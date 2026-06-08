"""
INDIA.RUNS - AI Candidate Ranking System
Redrob × H2S Hackathon

Core ranking engine: semantic JD understanding + multi-signal candidate scoring
"""

import json
import re
import math
from typing import List, Dict, Tuple, Any
from dataclasses import dataclass, field


# ─────────────────────────────────────────────
# DATA MODELS
# ─────────────────────────────────────────────

@dataclass
class JobDescription:
    title: str
    company: str
    raw_text: str
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    min_experience_years: int = 0
    max_experience_years: int = 99
    education_requirement: str = ""
    role_level: str = ""  # junior / mid / senior / lead
    domain: str = ""
    responsibilities: List[str] = field(default_factory=list)
    soft_skills: List[str] = field(default_factory=list)


@dataclass
class CandidateProfile:
    candidate_id: str
    name: str
    current_title: str
    years_of_experience: float
    skills: List[str]
    education_level: str          # high_school / bachelor / master / phd
    education_field: str
    previous_titles: List[str]
    companies: List[str]
    github_repos: int
    github_stars: int
    certifications: List[str]
    projects: List[str]
    achievements: List[str]
    soft_skills: List[str]
    activity_score: float         # platform engagement 0-1
    profile_completeness: float   # 0-1
    career_trajectory: str        # ascending / lateral / descending / early


# ─────────────────────────────────────────────
# JD PARSER
# ─────────────────────────────────────────────

# Skill synonym mapping for semantic expansion
SKILL_SYNONYMS = {
    "ml": ["machine learning", "ml", "machine-learning"],
    "dl": ["deep learning", "neural network", "neural networks", "dl"],
    "nlp": ["natural language processing", "nlp", "text mining", "language model"],
    "python": ["python", "python3", "py"],
    "javascript": ["javascript", "js", "node.js", "nodejs", "node"],
    "typescript": ["typescript", "ts"],
    "react": ["react", "reactjs", "react.js"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite", "database query"],
    "aws": ["aws", "amazon web services", "ec2", "s3", "lambda", "cloud"],
    "docker": ["docker", "container", "containerization"],
    "kubernetes": ["kubernetes", "k8s", "container orchestration"],
    "data science": ["data science", "data scientist", "analytics", "statistical analysis"],
    "llm": ["llm", "large language model", "gpt", "language model", "generative ai"],
    "vector db": ["vector database", "pinecone", "weaviate", "chroma", "faiss", "vector store"],
    "api": ["api", "rest", "restful", "graphql", "web service"],
    "ci/cd": ["ci/cd", "devops", "jenkins", "github actions", "continuous integration"],
}

ROLE_LEVEL_KEYWORDS = {
    "junior": ["junior", "entry level", "entry-level", "fresher", "0-2 years", "graduate"],
    "mid": ["mid", "mid-level", "2-5 years", "3+ years", "intermediate"],
    "senior": ["senior", "5+ years", "sr.", "experienced", "lead developer"],
    "lead": ["lead", "principal", "staff", "architect", "head of", "vp of engineering"],
}

EDUCATION_KEYWORDS = {
    "phd": ["phd", "ph.d", "doctorate", "doctoral"],
    "master": ["master", "msc", "m.tech", "ms ", "m.s.", "mba", "m.e."],
    "bachelor": ["bachelor", "bsc", "b.tech", "b.e.", "b.s.", "be ", "btech", "undergraduate"],
    "high_school": ["high school", "12th", "diploma"],
}


def parse_jd(jd_text: str, title: str = "Software Engineer", company: str = "Company") -> JobDescription:
    """Parse a job description into structured signals."""
    text_lower = jd_text.lower()

    jd = JobDescription(title=title, company=company, raw_text=jd_text)

    # Extract skills using synonym expansion
    found_skills = set()
    for canonical, variants in SKILL_SYNONYMS.items():
        for variant in variants:
            if variant in text_lower:
                found_skills.add(canonical)
                break

    # Separate required vs preferred
    required_section = ""
    preferred_section = ""
    for line in jd_text.split("\n"):
        ll = line.lower()
        if any(k in ll for k in ["required", "must have", "mandatory", "essential"]):
            required_section += line + " "
        elif any(k in ll for k in ["preferred", "nice to have", "plus", "bonus", "good to have"]):
            preferred_section += line + " "

    if required_section:
        req_lower = required_section.lower()
        for canonical, variants in SKILL_SYNONYMS.items():
            if any(v in req_lower for v in variants):
                jd.required_skills.append(canonical)
    if preferred_section:
        pref_lower = preferred_section.lower()
        for canonical, variants in SKILL_SYNONYMS.items():
            if any(v in pref_lower for v in variants):
                jd.preferred_skills.append(canonical)

    # If sections aren't explicit, all found skills are "required"
    if not jd.required_skills:
        jd.required_skills = list(found_skills)

    # Experience years extraction
    exp_patterns = [
        r'(\d+)\+?\s*(?:to|-)\s*(\d+)\s*years?',
        r'(\d+)\+\s*years?',
        r'minimum\s+(\d+)\s*years?',
        r'at\s+least\s+(\d+)\s*years?',
    ]
    for pattern in exp_patterns:
        m = re.search(pattern, text_lower)
        if m:
            groups = m.groups()
            if len(groups) == 2 and groups[1]:
                jd.min_experience_years = int(groups[0])
                jd.max_experience_years = int(groups[1])
            else:
                jd.min_experience_years = int(groups[0])
            break

    # Education requirement
    for level, kw_list in EDUCATION_KEYWORDS.items():
        if any(kw in text_lower for kw in kw_list):
            jd.education_requirement = level
            break

    # Role level
    for level, kw_list in ROLE_LEVEL_KEYWORDS.items():
        if any(kw in text_lower for kw in kw_list):
            jd.role_level = level
            break

    # Domain inference
    domain_signals = {
        "fintech": ["fintech", "banking", "payment", "finance", "trading"],
        "healthtech": ["health", "medical", "clinical", "hospital", "pharma"],
        "ecommerce": ["ecommerce", "e-commerce", "retail", "marketplace"],
        "saas": ["saas", "b2b", "enterprise software", "platform"],
        "ai/ml": ["ai", "machine learning", "deep learning", "nlp", "data science"],
        "infrastructure": ["devops", "cloud", "infrastructure", "platform engineer"],
    }
    for domain, signals in domain_signals.items():
        if any(s in text_lower for s in signals):
            jd.domain = domain
            break

    # Soft skills
    soft_skill_words = ["communication", "teamwork", "leadership", "problem solving",
                        "analytical", "critical thinking", "mentoring", "collaboration"]
    jd.soft_skills = [s for s in soft_skill_words if s in text_lower]

    return jd


# ─────────────────────────────────────────────
# SKILL MATCHING  (TF-IDF style without ML)
# ─────────────────────────────────────────────

def normalize_skill(skill: str) -> str:
    return skill.lower().strip()


def skill_match_score(candidate_skills: List[str], jd_required: List[str], jd_preferred: List[str]) -> Tuple[float, float, List[str], List[str]]:
    """
    Returns (required_coverage, preferred_coverage, matched_required, matched_preferred)
    Uses synonym expansion for semantic matching.
    """
    c_skills_normalized = {normalize_skill(s) for s in candidate_skills}

    # Expand candidate skills through synonyms
    c_skills_expanded = set(c_skills_normalized)
    for canonical, variants in SKILL_SYNONYMS.items():
        if any(v in c_skills_expanded for v in variants):
            c_skills_expanded.add(canonical)
            c_skills_expanded.update(variants)

    matched_req = []
    for req in jd_required:
        req_variants = SKILL_SYNONYMS.get(normalize_skill(req), [normalize_skill(req)])
        if any(v in c_skills_expanded for v in req_variants) or normalize_skill(req) in c_skills_expanded:
            matched_req.append(req)

    matched_pref = []
    for pref in jd_preferred:
        pref_variants = SKILL_SYNONYMS.get(normalize_skill(pref), [normalize_skill(pref)])
        if any(v in c_skills_expanded for v in pref_variants) or normalize_skill(pref) in c_skills_expanded:
            matched_pref.append(pref)

    req_coverage = len(matched_req) / max(len(jd_required), 1)
    pref_coverage = len(matched_pref) / max(len(jd_preferred), 1)

    return req_coverage, pref_coverage, matched_req, matched_pref


# ─────────────────────────────────────────────
# EXPERIENCE SCORING
# ─────────────────────────────────────────────

def experience_score(candidate: CandidateProfile, jd: JobDescription) -> float:
    """Score experience fit. Peak at ideal range, diminishing returns for over-qualification."""
    years = candidate.years_of_experience
    min_y, max_y = jd.min_experience_years, jd.max_experience_years

    if max_y == 99:
        max_y = min_y + 10  # open-ended: treat as min+10

    if years < min_y:
        # Under-qualified: linear penalty
        deficit = min_y - years
        score = max(0, 1 - (deficit / max(min_y, 1)) * 0.8)
    elif years <= max_y:
        # In range: full score
        score = 1.0
    else:
        # Over-qualified: slight penalty (diminishing returns)
        excess = years - max_y
        score = max(0.6, 1 - (excess / (max_y + 1)) * 0.2)

    return score


# ─────────────────────────────────────────────
# EDUCATION SCORING
# ─────────────────────────────────────────────

EDUCATION_RANK = {"high_school": 1, "bachelor": 2, "master": 3, "phd": 4}
EDUCATION_FIELD_MATCH_BONUS = {
    "computer science", "software engineering", "information technology",
    "data science", "electrical engineering", "mathematics", "statistics",
}


def education_score(candidate: CandidateProfile, jd: JobDescription) -> float:
    candidate_rank = EDUCATION_RANK.get(candidate.education_level, 0)
    required_rank = EDUCATION_RANK.get(jd.education_requirement, 2)  # default: bachelor

    if candidate_rank >= required_rank:
        base = 1.0
    else:
        base = 0.4 + 0.2 * (candidate_rank / required_rank)

    field_bonus = 0.1 if candidate.education_field.lower() in EDUCATION_FIELD_MATCH_BONUS else 0
    return min(1.0, base + field_bonus)


# ─────────────────────────────────────────────
# BEHAVIORAL / PROFILE SIGNALS
# ─────────────────────────────────────────────

def behavioral_score(candidate: CandidateProfile) -> float:
    """
    Score based on behavioral/activity signals:
    - GitHub activity (repos, stars)
    - Platform engagement
    - Profile completeness
    - Career trajectory
    """
    # GitHub signal: log-normalized
    github_signal = 0
    if candidate.github_repos > 0:
        repo_score = min(1.0, math.log(candidate.github_repos + 1) / math.log(51))  # 50 repos = max
        star_score = min(1.0, math.log(candidate.github_stars + 1) / math.log(1001))  # 1000 stars = max
        github_signal = 0.6 * repo_score + 0.4 * star_score

    # Trajectory bonus
    trajectory_scores = {
        "ascending": 1.0,
        "early": 0.8,
        "lateral": 0.6,
        "descending": 0.3,
    }
    trajectory = trajectory_scores.get(candidate.career_trajectory, 0.5)

    # Certifications
    cert_signal = min(1.0, len(candidate.certifications) / 3)

    # Combine
    score = (
        0.35 * github_signal +
        0.30 * trajectory +
        0.20 * candidate.activity_score +
        0.15 * cert_signal
    )
    return score


# ─────────────────────────────────────────────
# PROFILE QUALITY VALIDATOR
# ─────────────────────────────────────────────

def validate_profile_quality(candidate: CandidateProfile) -> Tuple[float, List[str]]:
    """
    Detect inconsistent, low-quality, or suspicious profiles.
    Returns (quality_multiplier 0-1, list of flags).
    """
    flags = []
    penalty = 1.0

    # Completeness check
    if candidate.profile_completeness < 0.3:
        flags.append("INCOMPLETE_PROFILE")
        penalty *= 0.7

    # Skills vs experience mismatch
    if candidate.years_of_experience > 10 and len(candidate.skills) < 3:
        flags.append("SKILLS_SPARSE_FOR_EXPERIENCE")
        penalty *= 0.85

    # Too many skills (keyword stuffing)
    if len(candidate.skills) > 50:
        flags.append("POSSIBLE_KEYWORD_STUFFING")
        penalty *= 0.90

    # Zero activity despite long tenure
    if candidate.years_of_experience > 5 and candidate.activity_score < 0.05:
        flags.append("LOW_ACTIVITY_LONG_TENURE")
        penalty *= 0.92

    # Experience inflated check: experience > 45 years unrealistic
    if candidate.years_of_experience > 45:
        flags.append("SUSPICIOUS_EXPERIENCE_YEARS")
        penalty *= 0.5

    return max(0.1, penalty), flags


# ─────────────────────────────────────────────
# COMPOSITE SCORER
# ─────────────────────────────────────────────

WEIGHTS = {
    "skill_required": 0.35,
    "skill_preferred": 0.10,
    "experience": 0.20,
    "education": 0.10,
    "behavioral": 0.15,
    "completeness": 0.10,
}


@dataclass
class RankedCandidate:
    candidate: CandidateProfile
    rank: int
    total_score: float
    skill_required_score: float
    skill_preferred_score: float
    experience_score: float
    education_score: float
    behavioral_score: float
    completeness_score: float
    quality_multiplier: float
    quality_flags: List[str]
    matched_required_skills: List[str]
    matched_preferred_skills: List[str]
    explanation: str


def score_candidate(candidate: CandidateProfile, jd: JobDescription) -> RankedCandidate:
    """Full multi-signal scoring pipeline for a single candidate."""

    # 1. Validate profile quality
    quality_mult, quality_flags = validate_profile_quality(candidate)

    # 2. Skill matching
    req_cov, pref_cov, matched_req, matched_pref = skill_match_score(
        candidate.skills, jd.required_skills, jd.preferred_skills
    )

    # 3. Experience scoring
    exp_score = experience_score(candidate, jd)

    # 4. Education scoring
    edu_score = education_score(candidate, jd)

    # 5. Behavioral signals
    behav_score = behavioral_score(candidate)

    # 6. Completeness
    comp_score = candidate.profile_completeness

    # 7. Weighted composite
    raw_score = (
        WEIGHTS["skill_required"] * req_cov +
        WEIGHTS["skill_preferred"] * pref_cov +
        WEIGHTS["experience"] * exp_score +
        WEIGHTS["education"] * edu_score +
        WEIGHTS["behavioral"] * behav_score +
        WEIGHTS["completeness"] * comp_score
    )

    # 8. Apply quality multiplier (penalizes suspicious/low-quality profiles)
    final_score = raw_score * quality_mult

    # 9. Generate human-readable explanation
    explanation = _generate_explanation(
        candidate, jd, req_cov, matched_req, matched_pref,
        exp_score, edu_score, behav_score, quality_flags, final_score
    )

    return RankedCandidate(
        candidate=candidate,
        rank=0,  # assigned after sorting
        total_score=round(final_score * 100, 2),
        skill_required_score=round(req_cov * 100, 1),
        skill_preferred_score=round(pref_cov * 100, 1),
        experience_score=round(exp_score * 100, 1),
        education_score=round(edu_score * 100, 1),
        behavioral_score=round(behav_score * 100, 1),
        completeness_score=round(comp_score * 100, 1),
        quality_multiplier=round(quality_mult, 3),
        quality_flags=quality_flags,
        matched_required_skills=matched_req,
        matched_preferred_skills=matched_pref,
        explanation=explanation,
    )


def _generate_explanation(candidate, jd, req_cov, matched_req, matched_pref,
                           exp_score, edu_score, behav_score, quality_flags, final_score) -> str:
    """Generate grounded, fact-based explanation — no hallucinations."""
    parts = []

    skill_pct = int(req_cov * 100)
    parts.append(f"Matches {skill_pct}% of required skills ({', '.join(matched_req[:4]) or 'none'}).")

    if candidate.years_of_experience >= jd.min_experience_years:
        parts.append(f"{candidate.years_of_experience:.0f} yrs experience meets the {jd.min_experience_years}+ yr requirement.")
    else:
        parts.append(f"{candidate.years_of_experience:.0f} yrs experience is below the {jd.min_experience_years}+ yr requirement.")

    if behav_score > 0.6:
        parts.append(f"Strong platform signals: {candidate.github_repos} repos, {candidate.github_stars} GitHub stars.")
    elif behav_score > 0.3:
        parts.append("Moderate activity signals.")

    if matched_pref:
        parts.append(f"Preferred skills covered: {', '.join(matched_pref[:3])}.")

    if quality_flags:
        parts.append(f"⚠ Profile flags: {', '.join(quality_flags)}.")

    parts.append(f"Overall fit score: {final_score * 100:.1f}/100.")

    return " ".join(parts)


def rank_candidates(candidates: List[CandidateProfile], jd: JobDescription) -> List[RankedCandidate]:
    """Score and rank all candidates against a JD."""
    scored = [score_candidate(c, jd) for c in candidates]
    scored.sort(key=lambda x: x.total_score, reverse=True)
    for i, rc in enumerate(scored):
        rc.rank = i + 1
    return scored
