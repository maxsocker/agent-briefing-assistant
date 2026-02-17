import os
import re
import json
import logging
import time
import argparse
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY is missing. Add it to .env")

client = OpenAI(api_key=api_key)


def read_notes(path: str = "data/notes.txt") -> str:
    logger.info("Reading notes from %s", path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        logger.warning("Notes file not found.")
        return ""


def call_model_with_retry(prompt: str, retries: int = 2, delay_seconds: float = 1.0) -> str:
    last_error = None
    for attempt in range(retries + 1):
        try:
            response = client.responses.create(
                model="gpt-4.1-mini",
                input=prompt,
            )
            return response.output_text
        except Exception as e:
            last_error = e
            if attempt < retries:
                logger.warning("Model call failed (attempt %s). Retrying...", attempt + 1)
                time.sleep(delay_seconds)
            else:
                raise last_error


def keyword_relevance(question: str, notes: str) -> bool:
    q = question.lower()
    n = notes.lower()
    aliases = ["man utd", "man united", "manchester united", "prem", "premier league"]
    return any(a in q for a in aliases) and any(a in n for a in aliases)


def is_notes_relevant(question: str, notes: str) -> bool:
    if not notes.strip():
        return False
    if keyword_relevance(question, notes):
        return True

    check_prompt = (
        "Decide if the Notes are relevant to answer the Question.\n"
        "Return only YES or NO.\n\n"
        f"Notes:\n{notes}\n\n"
        f"Question:\n{question}\n"
    )
    decision = call_model_with_retry(check_prompt).strip().upper()
    return "YES" in decision


def is_basic_math_question(question: str) -> bool:
    q = question.strip().lower()
    patterns = [
        r"^what is\s+\d+\s*[\+\-\*/]\s*\d+\??$",
        r"^\d+\s*[\+\-\*/]\s*\d+\s*=?$",
    ]
    return any(re.match(p, q) for p in patterns)


def compute_confidence(question: str, use_notes: bool, had_error: bool = False) -> float:
    if had_error:
        return 0.0
    if use_notes:
        return 0.85
    if is_basic_math_question(question):
        return 0.95
    return 0.65


def compute_limitations(use_notes: bool) -> list:
    if use_notes:
        return ["Answer depends on the coverage and quality of local notes."]
    return ["No relevant local notes were used; answer may be generic."]


def build_structured_response(question: str, notes_path: str = "data/notes.txt") -> dict:
    logger.info("Received question: %s", question)
    notes = read_notes(notes_path)
    use_notes = is_notes_relevant(question, notes)
    logger.info("Using notes: %s", use_notes)

    if use_notes:
        prompt = (
            "Answer the question using the notes.\n"
            "Be concise and beginner-friendly.\n\n"
            f"Notes:\n{notes}\n\n"
            f"Question:\n{question}"
        )
        evidence = [notes_path]
    else:
        prompt = (
            "Answer the question clearly for a beginner.\n"
            "Do not use unrelated notes.\n\n"
            f"Question:\n{question}"
        )
        evidence = []

    answer_text = call_model_with_retry(prompt)
    confidence = compute_confidence(question, use_notes)
    limitations = compute_limitations(use_notes)

    return {
        "answer": answer_text,
        "notes_relevant": use_notes,
        "evidence_used": evidence,
        "confidence": confidence,
        "limitations": limitations,
    }


def answer(question: str, notes_path: str = "data/notes.txt") -> str:
    try:
        result = build_structured_response(question, notes_path)
        return json.dumps(result, indent=2)
    except RateLimitError:
        return json.dumps(
            {
                "answer": "API quota exceeded. Check billing/quota on platform.openai.com and try again.",
                "notes_relevant": False,
                "evidence_used": [],
                "confidence": 0.0,
                "limitations": ["Request failed before a reliable answer could be produced."],
            },
            indent=2,
        )
    except Exception as e:
        logger.error("Unexpected error: %s", e)
        return json.dumps(
            {
                "answer": "Something went wrong. Check logs and try again.",
                "notes_relevant": False,
                "evidence_used": [],
                "confidence": 0.0,
                "limitations": ["Request failed before a reliable answer could be produced."],
            },
            indent=2,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Beginner AI briefing assistant")
    parser.add_argument("--question", type=str, help="Question to answer")
    parser.add_argument("--notes-path", type=str, default="data/notes.txt", help="Path to notes file")
    args = parser.parse_args()

    if args.question:
        user_question = args.question
    else:
        user_question = input("Ask a question: ")

    print("\n" + answer(user_question, args.notes_path))
