"""
Synthetic candidate data generator.
Creates realistic profiles for the INDIA.RUNS hackathon dataset format.
"""

import random
from typing import List
from src.ranking_engine import CandidateProfile

random.seed(42)

# ── Name pool (India-representative)
FIRST_NAMES = [
    "Arjun", "Priya", "Rahul", "Sneha", "Vikram", "Ananya", "Rohan", "Kavya",
    "Aditya", "Pooja", "Kiran", "Meera", "Nikhil", "Divya", "Siddharth", "Nisha",
    "Abhishek", "Ritu", "Gaurav", "Shreya", "Hardik", "Tanvi", "Yash", "Ishita",
    "Manish", "Deepika", "Suresh", "Lakshmi", "Rajesh", "Preeti", "Amit", "Swati",
    "Varun", "Aishwarya", "Prakash", "Sonal", "Vivek", "Neha", "Ajay", "Pallavi",
]
LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Kumar", "Verma", "Gupta", "Mehta", "Shah",
    "Joshi", "Reddy", "Nair", "Iyer", "Rao", "Pillai", "Chatterjee", "Das",
    "Bose", "Mishra", "Tiwari", "Pandey", "Banerjee", "Chopra", "Malhotra", "Kapoor",
    "Desai", "Patil", "Naik", "Hegde", "Shetty", "Menon", "Krishnan", "Subramaniam",
]

COMPANIES = [
    "Infosys", "TCS", "Wipro", "HCL Technologies", "Tech Mahindra",
    "Flipkart", "Swiggy", "Razorpay", "CRED", "Zepto",
    "Zomato", "Paytm", "PhonePe", "Freshworks", "Zoho",
    "Ola", "Byju's", "Unacademy", "Meesho", "ShareChat",
    "Google India", "Microsoft India", "Amazon India", "Walmart Global Tech",
    "Thoughtworks", "Accenture", "Capgemini", "Cognizant", "Mphasis",
    "Lenskart", "Urban Company", "Dream11", "MakeMyTrip", "Nykaa",
]

TECH_SKILLS_POOL = [
    "python", "javascript", "typescript", "java", "go", "rust", "scala", "c++", "ruby",
    "react", "angular", "vue", "next.js", "node.js", "django", "flask", "fastapi", "spring boot",
    "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible",
    "ml", "dl", "nlp", "computer vision", "data science", "pandas", "numpy", "scikit-learn",
    "llm", "vector db", "langchain", "huggingface", "pytorch", "tensorflow",
    "kafka", "rabbitmq", "spark", "hadoop", "airflow", "dbt",
    "ci/cd", "git", "api", "microservices", "system design", "data structures", "algorithms",
    "graphql", "grpc", "oauth", "websocket",
]

SOFT_SKILLS_POOL = [
    "communication", "teamwork", "leadership", "problem solving",
    "analytical", "critical thinking", "mentoring", "collaboration", "agile", "scrum",
]

CERTIFICATIONS = [
    "AWS Certified Solutions Architect", "Google Cloud Professional",
    "Certified Kubernetes Administrator", "TensorFlow Developer Certificate",
    "Microsoft Azure Fundamentals", "MongoDB Certified Developer",
    "Certified Scrum Master", "PMP", "GATE Qualified",
    "IBM Data Science Professional", "Deep Learning Specialization (Coursera)",
]

TITLES_BY_LEVEL = {
    "junior": [
        "Software Engineer", "Junior Developer", "Associate Engineer",
        "Backend Developer", "Frontend Developer", "Data Analyst",
    ],
    "mid": [
        "Software Engineer II", "Senior Software Engineer", "Full Stack Developer",
        "Data Scientist", "ML Engineer", "DevOps Engineer", "Backend Engineer",
    ],
    "senior": [
        "Senior Engineer", "Staff Engineer", "Senior Data Scientist",
        "Principal Engineer", "Engineering Lead", "Senior ML Engineer",
    ],
    "lead": [
        "Engineering Manager", "Principal Engineer", "Staff Engineer",
        "VP of Engineering", "CTO", "Director of Engineering", "Head of Data",
    ],
}

EDUCATION_FIELDS = [
    "computer science", "software engineering", "information technology",
    "electronics engineering", "mathematics", "data science",
    "mechanical engineering", "civil engineering", "physics", "economics",
]


def _pick_skills(level: str, specialization: str = "fullstack") -> List[str]:
    core = ["python", "git", "sql", "api"]
    if specialization == "ml":
        extras = ["ml", "dl", "nlp", "pytorch", "tensorflow", "pandas", "numpy", "data science", "python", "vector db"]
    elif specialization == "frontend":
        extras = ["javascript", "typescript", "react", "next.js", "css", "graphql"]
    elif specialization == "backend":
        extras = ["python", "java", "go", "postgresql", "redis", "kafka", "docker", "kubernetes", "aws", "microservices"]
    elif specialization == "devops":
        extras = ["aws", "docker", "kubernetes", "terraform", "ci/cd", "ansible", "gcp"]
    elif specialization == "llm":
        extras = ["llm", "python", "langchain", "vector db", "huggingface", "nlp", "ml", "api", "fastapi"]
    else:
        extras = random.sample(TECH_SKILLS_POOL, k=min(8, len(TECH_SKILLS_POOL)))

    level_extra_count = {"junior": 2, "mid": 4, "senior": 6, "lead": 5}
    n_extra = level_extra_count.get(level, 4)
    remaining = [s for s in TECH_SKILLS_POOL if s not in core + extras]
    skills = list(set(core + extras + random.sample(remaining, k=min(n_extra, len(remaining)))))
    return skills


def generate_candidates(n: int = 100, target_spec: str = "mixed") -> List[CandidateProfile]:
    candidates = []
    specializations = ["ml", "backend", "frontend", "devops", "llm", "fullstack"]

    for i in range(n):
        cid = f"CAND_{i+1:04d}"
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

        # Determine level and experience
        level_weights = [0.25, 0.40, 0.25, 0.10]  # junior, mid, senior, lead
        level = random.choices(["junior", "mid", "senior", "lead"], weights=level_weights)[0]
        exp_ranges = {"junior": (0.5, 2.5), "mid": (2.5, 6), "senior": (6, 12), "lead": (10, 20)}
        yoe = round(random.uniform(*exp_ranges[level]), 1)

        # Specialization
        if target_spec == "mixed":
            spec = random.choice(specializations)
        else:
            spec = target_spec if random.random() > 0.3 else random.choice(specializations)

        skills = _pick_skills(level, spec)

        # Education
        edu_weights = {"junior": ["bachelor", "master", "high_school"],
                       "mid": ["bachelor", "master"],
                       "senior": ["bachelor", "master", "phd"],
                       "lead": ["bachelor", "master", "phd"]}
        edu_level = random.choice(edu_weights.get(level, ["bachelor", "master"]))
        edu_field = random.choice(EDUCATION_FIELDS)

        # Career trajectory
        trajectory_weights = [0.55, 0.25, 0.15, 0.05]
        trajectory = random.choices(["ascending", "lateral", "early", "descending"], weights=trajectory_weights)[0]

        # GitHub activity
        is_open_source = random.random() > 0.5
        github_repos = random.randint(3, 45) if is_open_source else random.randint(0, 8)
        github_stars = random.randint(0, 200) if github_repos > 10 else random.randint(0, 30)

        # Platform activity
        activity_score = round(random.betavariate(2, 3), 3)  # skewed toward lower activity

        # Profile completeness
        completeness = round(random.betavariate(3, 2), 3)  # skewed toward higher completeness

        # Companies (1–3)
        n_companies = {"junior": 1, "mid": 2, "senior": 3, "lead": 3}[level]
        companies = random.sample(COMPANIES, k=min(n_companies, len(COMPANIES)))
        prev_titles = [random.choice(TITLES_BY_LEVEL.get(level, ["Engineer"])) for _ in range(len(companies))]

        current_title = random.choice(TITLES_BY_LEVEL[level])
        certifications = random.sample(CERTIFICATIONS, k=random.randint(0, 3))
        soft_skills = random.sample(SOFT_SKILLS_POOL, k=random.randint(2, 5))

        projects = [f"Project_{chr(65 + j)}" for j in range(random.randint(1, 5))]
        achievements = []
        if random.random() > 0.6:
            achievements.append("Reduced system latency by 40%")
        if random.random() > 0.7:
            achievements.append("Led a team of 5 engineers")
        if random.random() > 0.8:
            achievements.append("Open source contributor (500+ stars)")

        # Inject a few bad profiles
        if i < 5:  # first 5 are deliberately flawed for validation testing
            if i == 0:
                skills = []  # no skills
            elif i == 1:
                completeness = 0.1  # very incomplete
            elif i == 2:
                yoe = 60  # suspicious
            elif i == 3:
                skills = TECH_SKILLS_POOL  # keyword stuffing
            elif i == 4:
                activity_score = 0.0

        candidates.append(CandidateProfile(
            candidate_id=cid,
            name=name,
            current_title=current_title,
            years_of_experience=yoe,
            skills=skills,
            education_level=edu_level,
            education_field=edu_field,
            previous_titles=prev_titles,
            companies=companies,
            github_repos=github_repos,
            github_stars=github_stars,
            certifications=certifications,
            projects=projects,
            achievements=achievements,
            soft_skills=soft_skills,
            activity_score=activity_score,
            profile_completeness=completeness,
            career_trajectory=trajectory,
        ))

    return candidates
