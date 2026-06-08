# INDIA.RUNS — AI Candidate Ranking System
**Redrob × H2S Hackathon Submission**

> Build what next India runs on — an AI recruiter that ranks candidates the way a great recruiter would, not by matching keywords but by actually understanding who fits the role.

---

## Problem

Recruiters reviewing hundreds of profiles still miss the right candidates because keyword filters can't see:
- Semantic equivalence (ML ≈ machine learning ≈ neural networks)
- Career trajectory (ascending vs. stagnant)
- Behavioral signals (GitHub activity, platform engagement)
- Profile quality issues (keyword stuffing, suspicious data)

---

## Solution Architecture

```
Job Description Text
       │
       ▼
┌─────────────────────┐
│   JD Parser         │  Extracts: required skills, preferred skills,
│   (NLP + Regex)     │  experience range, education, role level, domain
└─────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                  Multi-Signal Scorer                    │
│                                                         │
│  ① Skill Matching   (35%) — Synonym-expanded coverage   │
│  ② Experience Fit   (20%) — Range-aware, not binary     │
│  ③ Behavioral Sigs  (15%) — GitHub, trajectory, certs   │
│  ④ Preferred Skills (10%) — Bonus for nice-to-haves     │
│  ⑤ Education Fit    (10%) — Level + field relevance     │
│  ⑥ Completeness     (10%) — Profile quality signal      │
└─────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────┐
│  Profile Validator  │  Detects: keyword stuffing, incomplete,
│                     │  suspicious experience, low activity
└─────────────────────┘
       │ Quality Multiplier (0-1)
       ▼
┌─────────────────────┐
│  Ranked Output CSV  │  Rank, Score, Skill breakdown, Explanation
└─────────────────────┘
```

---

## Key Differentiators

| Traditional Systems | Our System |
|---|---|
| Keyword match | Semantic synonym expansion |
| Binary skill check | Weighted coverage % |
| Ignores trajectory | Career momentum signal |
| No quality validation | Detects suspicious profiles |
| Black box | Grounded, fact-based explanation |
| Experience binary | Range-aware scoring with over-qualification handling |

---

## Files

```
india_runs/
├── main.py                  # Entry point: run full pipeline
├── src/
│   ├── ranking_engine.py    # Core scoring logic
│   └── data_generator.py    # Synthetic candidate data
├── output/
│   └── ranked_candidates.csv  # Generated ranked output
├── requirements.txt
└── README.md
```

---

## Running

```bash
# Install dependencies
pip install -r requirements.txt

# Run with default sample JD
python main.py

# Run with your own JD file
python main.py path/to/jd.txt
```

---

## Scoring Breakdown

Each candidate gets a score 0-100, composed of:

| Signal | Weight | How Measured |
|--------|--------|-------------|
| Required Skills | 35% | % of JD required skills matched (with synonym expansion) |
| Experience | 20% | Range-aware fit (penalty for under, slight penalty for over) |
| Behavioral | 15% | GitHub repos/stars, career trajectory, certifications |
| Preferred Skills | 10% | % of nice-to-have skills matched |
| Education | 10% | Level meets requirement + field relevance bonus |
| Profile Completeness | 10% | How complete the candidate's profile is |

A **quality multiplier** (0.1–1.0) is applied to penalize:
- Incomplete profiles (`< 30%` completeness)
- Keyword stuffing (`> 50` skills listed)
- Suspicious experience years (`> 45`)
- Low activity despite long tenure

---

## Explainability

Every ranked candidate gets a natural-language explanation grounded in factual signals only — no hallucinated reasoning. Example:

> *"Matches 90% of required skills (ml, python, nlp, vector db). 5.4 yrs experience meets the 4+ yr requirement. Strong platform signals: 28 repos, 145 GitHub stars. Preferred skills covered: aws, langchain. Overall fit score: 78.2/100."*

---

## Tech Stack

- **Python 3.10+** — core language
- **Standard library only** (csv, re, math, dataclasses) — zero ML dependency at runtime
- **Synonym expansion** — hand-crafted, domain-specific semantic graph
- **Weighted composite scoring** — interpretable, auditable

---

## Runtime & Compute

- **100 candidates in < 0.5 seconds** on any machine
- No GPU required, no API calls, no external dependencies beyond Python stdlib
- Scales linearly: 10,000 candidates < 5 seconds

---

## Team

**INDIA.RUNS Hackathon Submission**  
Team: **DAY-M** | Team Leader: **Kaluputi Mohan**  
Built for Redrob × H2S | June 2026
