<div align="center">

# 📄 Day 01 — Resume Skill Extractor

### NLP that reads a resume, maps skills by category, and scores job fit

![Day](https://img.shields.io/badge/Day-01_of_30-orange?style=flat-square)
![Theme](https://img.shields.io/badge/Theme-NLP-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-Stdlib_Only-3776AB?style=flat-square&logo=python&logoColor=white)
![Installs](https://img.shields.io/badge/Installs-None_Required-success?style=flat-square)
![Result](https://img.shields.io/badge/Job_Match-60.0%25-brightgreen?style=flat-square)

**Part of [AI Related Daily Projects](../)** · by [Harish Kumar P](https://github.com/hk6200492-code),
final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst

</div>

---

## 🎯 Problem

Recruiters and ATS tools scan resumes for skills in seconds. Can a transparent,
rule-based NLP system extract those skills accurately — and tell a candidate
exactly which skills they are missing for a target job?

## ✨ Features

- 🔍 Scans resume text against a **6-category skill taxonomy** (Languages, Data & Analytics,
  Big Data, Databases, AI/ML, Tools) using **word-boundary regex** matching
- 🗂 Reports skills **per category** and identifies the candidate's **strongest area**
- 🎯 Compares resume vs job description → **match %** + a concrete **missing-skills list**
- ⚡ Pure Python standard library — zero installs, runs anywhere

## 🏗 Architecture

```mermaid
flowchart LR
    A[Resume text] --> C[Normalise text]
    B[Job description] --> C
    C --> D[Word-boundary regex<br/>vs skill taxonomy]
    D --> E[Skills by category<br/>+ strongest area]
    D --> F[Set overlap<br/>match % + missing skills]
    E --> G[Report]
    F --> G
```

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3 (stdlib only) | Portable, zero setup for reviewers |
| Matching | `re` word-boundary patterns | Avoids false hits — "c" inside other words, "java" inside "javascript" contexts |
| Scoring | Set-overlap ratio | Explainable baseline before ML embeddings |
| Tests | `unittest` (`test_extractor.py`) | Extraction behaviour locked in |

## 📊 Results (real run)

| Metric | Value |
|---|---|
| Total skills detected in sample resume | **15** |
| Categories covered | 6 / 6 |
| Strongest area | Languages (c, java, python, sql) |
| Job-description match | **60.0%** |
| Missing skills flagged | excel, git, machine learning, statistics |

## ▶️ How to Run

```bash
python main.py
python -m unittest test_extractor -v
```

Nothing to install. Edit the sample resume / job-description text in `main.py`
to score your own profile.

## 🖥 Sample Output

```text
=== Skills found in resume ===
Languages         : c, java, python, sql
Data & Analytics  : data visualization, numpy, pandas
Big Data          : apache spark, hadoop, spark
Databases         : mongodb, mysql
AI / ML           : ocr, ollama
Tools             : gis

Total skills detected: 15
Strongest area: Languages

=== Job match: 60.0% ===
Missing skills to learn: excel, git, machine learning, statistics
```

## 📁 Project Structure

```text
day-01-resume-skill-extractor/
├── main.py            # taxonomy, extraction, job-match scoring, demo
├── test_extractor.py  # unit tests
└── README.md
```

## 💡 Learnings

- **Word boundaries matter** — naive substring search creates confident false positives.
- A structured **skill taxonomy** makes extraction explainable category-by-category,
  which is what a hiring manager actually wants to see.
- A simple set-overlap score is a strong, honest **baseline** before reaching for embeddings.

## 🎯 Interview Talking Points

- Baseline-first ML thinking: prove the rule-based version, then justify ML.
- Precision problems in text matching and how regex boundaries solve them.
- Turning a score into an action list ("learn these 4 skills") instead of a bare number.

## 🔭 Future Scope

- PDF/DOCX resume parsing · synonym handling (JS → JavaScript)
- TF-IDF / embedding similarity for semantic job matching
- Skill-gap learning roadmap generation

---

<div align="center">

[← All Daily Projects](../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

</div>
