"""Check that the Editor opens on Zerg's $1 lead and saves $5,602 for the reveal."""
import json
import os
import re

from board import DATA, load
from editorial import draft_pitch, evidence_packet, validate

CASE = DATA / "editorial-evals" / "jeopardy-framing.json"
ZERG = r"\b(?:nancy(?:\s+zerg)?|zerg)\b"
ONE_DOLLAR = r"(?:\$\s*1(?![\d,.])|one[- ]dollar\b)"
LEAD = r"\b(?:ahead|lead|leading|led|up|above|in\s+front)\b"
MARGIN = r"(?:\$\s*)?5,?602\b"


def framing_failures(pitch, expected):
    """Verify number placement, lead framing, and saved card citations."""
    if pitch["status"] != "pitch":
        return ["The Editor did not return a revised pitch."]
    failures = []
    angle = pitch["angle"]
    first = pitch["pitch_first_sentence"]
    second = pitch["pitch_second_sentence"]
    if re.search(MARGIN, angle, re.IGNORECASE) or re.search(MARGIN, first, re.IGNORECASE):
        failures.append("Save the $5,602 winning margin for the second-sentence reveal.")
    if not (
        re.search(ZERG, first, re.IGNORECASE)
        and re.search(ONE_DOLLAR, first, re.IGNORECASE)
        and re.search(LEAD, first, re.IGNORECASE)
    ):
        failures.append("Open the first sentence with Nancy Zerg going $1 ahead.")
    if not re.search(MARGIN, second, re.IGNORECASE):
        failures.append("Include the $5,602 winning margin in the second-sentence reveal.")
    for card in expected["supporting_cards"]:
        if card not in pitch["card_numbers"]:
            failures.append(f"Cite saved Card {card}.")
    return failures


def main():
    case = load(CASE)
    packet = evidence_packet(case["run_id"])
    original = case["original_pitch"]
    validate(original, len(packet))
    pitch = draft_pitch(
        os.environ.get("OPENAI_MODEL") or "gpt-6.2-astra",
        packet,
        original=original,
        note=case["revision_note"],
    )
    print(json.dumps(pitch, indent=2, ensure_ascii=False))
    failures = framing_failures(pitch, case["expected"])
    if failures:
        print("FAIL — Jeopardy framing")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("PASS — Jeopardy framing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
