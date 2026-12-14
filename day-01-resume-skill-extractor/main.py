"""
Day 01 — Resume Skill Extractor (NLP)
--------------------------------------
Extracts technical skills from resume text, scores them by category,
and matches a candidate against a job description with a fit percentage.

Pure Python standard library. No downloads, no API keys.
Run:  python main.py
"""

import re
from collections import Counter

SKILL_DB = {
    "Languages": ["python", "sql", "java", "c", "javascript", "r", "scala"],
    "Data & Analytics": ["pandas", "numpy", "excel", "power bi", "tableau",
                         "data visualization", "eda", "statistics"],
    "Big Data": ["hadoop", "spark", "apache spark", "hive", "kafka", "etl"],
    "Databases": ["mysql", "mongodb", "postgresql", "dbms"],
    "AI / ML": ["machine learning", "deep learning", "nlp", "llm", "ollama",
                "generative ai", "ocr", "scikit-learn", "tensorflow"],
    "Tools": ["git", "github", "docker", "linux", "gis"],
}

SAMPLE_RESUME = """
Harish Kumar P — Final-year CSE (Big Data Analytics) student.
Skills: Python, SQL, C, Java, Pandas, NumPy, Hadoop, Apache Spark,
MySQL, MongoDB. Built a Student Misconception Detection System using
Tesseract OCR, Ollama LLMs and fuzzy matching. MANGANEX uses machine
learning, GIS and satellite imagery. Smart Placement Management System
in Python and SQL with data visualization dashboards. Certified in
Python for Data Science, Hadoop Basics and SQL for Data Science.
"""

SAMPLE_JOB = """
Looking for a Data Analyst intern with Python, SQL, Pandas, Excel,
data visualization, statistics and machine learning basics.
Hadoop or Spark knowledge is a plus. Git required.
"""


def extract_skills(text):
    """Return {category: [skills found]} using word-boundary matching."""
    text = text.lower()
    found = {}
    for category, skills in SKILL_DB.items():
        hits = [s for s in skills
                if re.search(r"(?<![a-z])" + re.escape(s) + r"(?![a-z])", text)]
        if hits:
            found[category] = sorted(set(hits))
    return found


def match_score(resume_skills, job_skills):
    """Percentage of job skills present in the resume + missing list."""
    resume_flat = {s for v in resume_skills.values() for s in v}
    job_flat = {s for v in job_skills.values() for s in v}
    if not job_flat:
        return 0.0, []
    matched = resume_flat & job_flat
    return round(100 * len(matched) / len(job_flat), 1), sorted(job_flat - resume_flat)


def main():
    resume = extract_skills(SAMPLE_RESUME)
    job = extract_skills(SAMPLE_JOB)

    print("=== Skills found in resume ===")
    total = 0
    for category, skills in resume.items():
        print(f"{category:18s}: {', '.join(skills)}")
        total += len(skills)
    print(f"\nTotal skills detected: {total}")

    counts = Counter({c: len(s) for c, s in resume.items()})
    print("Strongest area:", counts.most_common(1)[0][0])

    score, missing = match_score(resume, job)
    print(f"\n=== Job match: {score}% ===")
    print("Missing skills to learn:", ", ".join(missing) if missing else "none 🎉")


if __name__ == "__main__":
    main()
