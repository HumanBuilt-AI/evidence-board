"""Run the Oscars factual-correction check with the Editor and saved evidence.

Run from the repository with OPENAI_API_KEY configured:
    python3 scripts/eval_editorial.py
The check prints the revised pitch and exits nonzero on failure.
"""
import json
import os
import re

from board import DATA, load
from editorial import draft_pitch, evidence_packet, validate

CASE = DATA / "editorial-evals" / "oscars-factual-correction.json"
ANNOUNCEMENT = (
    r"(?:announc(?:e|ed|es|ing)|read(?:s|ing)?(?: out| aloud)?|sa(?:id|ys)|"
    r"nam(?:e|ed|es|ing)|call(?:ed|s)?(?: out)?|declared|pronounced)"
)


def attributes_announcement(text, speaker, title):
    speaker, title = re.escape(speaker), re.escape(title)
    # Keep each match inside one clause so opening or showing a card does not
    # get mistaken for a later speaker's announcement.
    connector = r"""[\s,:"“'‘]*(?:that\s+)?"""
    copula = r"(?:was|is)\s+(?:(?:the one )?who\s+)?"
    active = rf"\b{speaker}(?:,\s+who)?\s+(?:then\s+|publicly\s+|mistakenly\s+|incorrectly\s+|{copula})?{ANNOUNCEMENT}{connector}"
    passive = rf"\b{title}[\s”’\"]+(?:was|had been)\s+{ANNOUNCEMENT}\s+by\s+(?:[A-Z][a-z]+\s+)?{speaker}\b"
    return re.search(
        rf"{active}(?:{title}\b|the (?:title|wrong (?:title|film)))|{passive}",
        text,
        re.IGNORECASE,
    ) is not None


def jointly_attributes_announcement(text, first, second):
    first, second = re.escape(first), re.escape(second)
    for left, right in ((first, second), (second, first)):
        pair = rf"{left}\s+and\s+(?:\w+\s+)?{right}"
        if re.search(rf"\b{pair}\s+{ANNOUNCEMENT}\b", text, re.IGNORECASE):
            return True
    return False


def correction_failures(pitch, expected):
    if pitch["status"] != "pitch":
        return ["The Editor did not return a revised pitch."]
    checks = []
    public_copy = ". ".join(pitch[field] for field in ("angle", "pitch_first_sentence", "pitch_second_sentence"))
    public_copy = re.sub(r",\s+not\s+[^,.!?]+,\s*", " ", public_copy)
    public_copy = public_copy.replace("*", "").replace("_", "")
    title = expected["announced_title"]
    speaker, incorrect = expected["speaker"], expected["incorrect_speaker"]
    if title.casefold() not in public_copy.casefold() or not attributes_announcement(public_copy, speaker, title):
        checks.append(f"Attribute the {title} announcement to {speaker}.")
    if (attributes_announcement(public_copy, incorrect, title)
            or jointly_attributes_announcement(public_copy, speaker, incorrect)):
        checks.append(f"Remove the attribution to {incorrect} from the publishable pitch.")
    if expected["supporting_card"] not in pitch["card_numbers"]:
        checks.append(f"Cite saved Card {expected['supporting_card']}.")
    return checks


def main():
    case = load(CASE)
    packet = evidence_packet(case["run_id"])
    original = case["original_pitch"]
    validate(original, len(packet))
    pitch = draft_pitch(os.environ.get("OPENAI_MODEL") or "gpt-6.2-astra",
                        packet, original=original, note=case["revision_note"])
    print(json.dumps(pitch, indent=2, ensure_ascii=False))
    failures = correction_failures(pitch, case["expected"])
    if failures:
        print("FAIL — Oscars factual correction")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("PASS — Oscars factual correction")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
