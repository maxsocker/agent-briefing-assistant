# Agent Briefing Assistant (Week 1)

A beginner AI agent project that answers questions with structured JSON output.

It can:
- read local notes from `data/notes.txt`
- decide whether notes are relevant
- answer using notes when relevant
- return evidence, confidence, and limitations
- handle retries and basic errors
- run tests with `pytest`

## Project Structure

- `src/main.py` -> main app logic
- `data/notes.txt` -> local notes/tool data source
- `tests/` -> test suite

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install openai python-dotenv pytest
Create .env (only once):

OPENAI_API_KEY=your_key_here
Run
Interactive mode:

python src/main.py
CLI mode:

python src/main.py --question "What affects Man Utd points this season?"
python src/main.py --question "What is a git commit?"
python src/main.py --question "What is a git commit?" --notes-path data/notes.txt
Test
pytest
Example Output
{
  "answer": "Man Utd's points this season are affected by consistency, injuries, and squad depth.",
  "notes_relevant": true,
  "evidence_used": ["data/notes.txt"],
  "confidence": 0.85,
  "limitations": ["Answer depends on the coverage and quality of local notes."]
}
Current Limitations
Relevance logic is simple (keywords + LLM fallback).
Confidence is heuristic, not a guaranteed truth probability.
Uses a single local notes file only.
No persistent memory across sessions yet.
