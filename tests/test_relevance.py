import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.main import read_notes, keyword_relevance


def test_read_notes_missing_file_returns_empty_string():
    text = read_notes("data/does_not_exist.txt")
    assert text == ""


def test_keyword_relevance_detects_man_utd_context():
    notes = "Manchester United season context and Premier League factors."
    question = "Where do you think Man Utd will finish in the prem?"
    assert keyword_relevance(question, notes) is True
