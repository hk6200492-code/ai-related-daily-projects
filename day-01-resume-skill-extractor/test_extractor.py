"""Unit tests for Day 01 Resume Skill Extractor. Run: python test_extractor.py"""
from main import SAMPLE_JOB, SAMPLE_RESUME, extract_skills, match_score


def test_extracts_known_skills():
    found = extract_skills("I know Python, SQL and Pandas.")
    flat = {s for v in found.values() for s in v}
    assert {"python", "sql", "pandas"} <= flat


def test_no_false_positive_inside_words():
    # 'c' and 'r' must not match inside other words
    found = extract_skills("Excellent communication and creativity")
    flat = {s for v in found.values() for s in v}
    assert "c" not in flat and "r" not in flat


def test_empty_text():
    assert extract_skills("") == {}
    assert extract_skills("no tech words here at all") == {}


def test_match_score_full_and_partial():
    resume = extract_skills("Python SQL Pandas")
    job = extract_skills("Python SQL")
    score, missing = match_score(resume, job)
    assert score == 100.0 and missing == []
    score, missing = match_score(extract_skills("Python"),
                                 extract_skills("Python SQL Excel"))
    assert score < 100.0 and "sql" in missing


def test_sample_resume_vs_job():
    score, missing = match_score(extract_skills(SAMPLE_RESUME),
                                 extract_skills(SAMPLE_JOB))
    assert 0 < score <= 100
    assert isinstance(missing, list)


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("All tests passed ✅")
