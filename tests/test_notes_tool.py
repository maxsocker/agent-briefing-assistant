import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.main import read_notes


def test_read_notes_returns_text():
    text = read_notes("data/notes.txt")
    assert "Manchester United season context" in text
