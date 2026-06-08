"""
INDIA.RUNS — Main Entry Point
Runs the full pipeline: parse JD → generate/load candidates → rank → output CSV
"""

import csv
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ranking_engine import parse_jd, rank_candidates
from src.data_generator import generate_candidates

# ──────────────────────────────────────────────
# SAMPLE JD: Senior ML / LLM Engineer at a fintech
# (Replace this with actual JD text or read from file)
# ──────────────────────────────────────────────
SAMPLE_JD = """
Senior Machine Learning Engineer — AI Platform Team

We are looking for a Senior ML Engineer to join our AI Platform team. 
You will build production-grade LLM and NLP pipelines that power our candidate intelligence features.

Required:
- 4+ years of experience in machine learning engineering
- Strong proficiency in Python and deep learning frameworks (PyTorch, TensorFlow)
- Hands-on experience with NLP and large language models (LLM)
- Experience with vector databases (Pinecone, Weaviate, FAISS, or Chroma)
- Solid understanding of ML system design and model serving
- Experience with REST APIs and microservices
- Bachelor's or Master's degree in Computer Science, Data Science, or related field

Preferred:
- Experience with LangChain or similar LLM orchestration frameworks
- AWS or GCP cloud experience
- Knowledge of CI/CD pipelines
- Open source contributions
- Strong analytical and communication skills

We value engineers who mentor others, take ownership, and can translate business problems into ML solutions.
5+ years of experience preferred.
"""

def run_pipeline(jd_text: str, n_candidates: int = 100, output_path: str = "output/ranked_candidates.csv"):
    print("=" * 60)
    print("INDIA.RUNS AI Candidate Ranking System")
    print("=" * 60)

    # Step 1: Parse JD
    print("\n[1/4] Parsing Job Description...")
    jd = parse_jd(
        jd_text=jd_text,
        title="Senior ML Engineer",
        company="Redrob AI Platform"
    )
    print(f"  Required Skills ({len(jd.required_skills)}): {', '.join(jd.required_skills)}")
    print(f"  Preferred Skills ({len(jd.preferred_skills)}): {', '.join(jd.preferred_skills)}")
    print(f"  Experience: {jd.min_experience_years}+ years")
    print(f"  Education: {jd.education_requirement}")
    print(f"  Domain: {jd.domain}")

    # Step 2: Load/generate candidates
    print(f"\n[2/4] Loading {n_candidates} candidate profiles...")
    candidates = generate_candidates(n=n_candidates, target_spec="ml")
    print(f"  Loaded {len(candidates)} candidates.")

    # Step 3: Score & rank
    print("\n[3/4] Scoring and ranking candidates...")
    ranked = rank_candidates(candidates, jd)

    # Step 4: Output results
    print(f"\n[4/4] Writing ranked output to {output_path}...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fieldnames = [
        "rank", "candidate_id", "name", "current_title",
        "years_of_experience", "education_level", "education_field",
        "total_score_pct", "skill_required_score", "skill_preferred_score",
        "experience_score", "education_score", "behavioral_score", "completeness_score",
        "quality_multiplier", "quality_flags",
        "matched_required_skills", "matched_preferred_skills",
        "github_repos", "github_stars", "certifications",
        "companies", "career_trajectory", "explanation"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rc in ranked:
            c = rc.candidate
            writer.writerow({
                "rank": rc.rank,
                "candidate_id": c.candidate_id,
                "name": c.name,
                "current_title": c.current_title,
                "years_of_experience": c.years_of_experience,
                "education_level": c.education_level,
                "education_field": c.education_field,
                "total_score_pct": rc.total_score,
                "skill_required_score": rc.skill_required_score,
                "skill_preferred_score": rc.skill_preferred_score,
                "experience_score": rc.experience_score,
                "education_score": rc.education_score,
                "behavioral_score": rc.behavioral_score,
                "completeness_score": rc.completeness_score,
                "quality_multiplier": rc.quality_multiplier,
                "quality_flags": "|".join(rc.quality_flags),
                "matched_required_skills": ", ".join(rc.matched_required_skills),
                "matched_preferred_skills": ", ".join(rc.matched_preferred_skills),
                "github_repos": c.github_repos,
                "github_stars": c.github_stars,
                "certifications": " | ".join(c.certifications),
                "companies": " | ".join(c.companies),
                "career_trajectory": c.career_trajectory,
                "explanation": rc.explanation,
            })

    # Print top 10
    print("\n" + "=" * 60)
    print("TOP 10 CANDIDATES")
    print("=" * 60)
    for rc in ranked[:10]:
        c = rc.candidate
        flags = f" ⚠{','.join(rc.quality_flags)}" if rc.quality_flags else ""
        print(f"#{rc.rank:2d} | {c.name:<22} | {c.current_title:<28} | {c.years_of_experience:.1f}y | Score: {rc.total_score:.1f}{flags}")

    print(f"\n✓ Full results written to: {output_path}")
    print(f"✓ Total candidates ranked: {len(ranked)}")
    return ranked


if __name__ == "__main__":
    jd_text = SAMPLE_JD
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            jd_text = f.read()

    run_pipeline(
        jd_text=jd_text,
        n_candidates=100,
        output_path="output/ranked_candidates.csv"
    )
