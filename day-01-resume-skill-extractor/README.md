# Day 01 — Resume Skill Extractor 📄🤖

An NLP mini-project that reads resume text, extracts technical skills by
category, and scores how well the candidate matches a job description.

## What it does
- Scans resume text against a skill database (Languages, Data & Analytics,
  Big Data, Databases, AI/ML, Tools) using word-boundary regex matching
- Reports skills per category and the candidate's strongest area
- Compares resume vs job description → **match %** + missing skills to learn

## How to run
```bash
python main.py
```
Pure Python standard library — nothing to install.

## Sample output
```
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

## What I learned
- Word-boundary matching avoids false hits (e.g. "c" inside other words)
- Structuring a skill taxonomy makes extraction explainable
- A simple set-overlap score is a strong baseline before ML embeddings

**Tech:** Python · Regex · NLP basics
