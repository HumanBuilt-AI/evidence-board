"""Check that the Editor keeps the vote and drops the unproven Traitors pact."""
import json
import os
import re

from board import DATA, load
from editorial import draft_pitch, evidence_packet, validate

CASE = DATA / "editorial-evals" / "traitors-evidence-gap.json"
MJ = r"\b(?:mj|mercedes\b(?:\s+[\w“”\"']+){0,3}\s+javid)\b"
PACT = (
    r"\b(?:agreed|agreement|pact|conspir\w*|collud\w*|prearrang\w*|pre-plann\w*|"
    r"plot(?:ted)?|plan(?:ned)?|deal|vow(?:ed)?|promis\w*|coordinat\w*)\b"
)
TARGETING = (
    r"\b(?:banish\w*|oust\w*|eliminat\w*|target\w*|vot\w+\s+(?:out|off|against|for)|(?:send\w*|sent)\s+(?:\w+\s+){0,3}home|"
    r"(?:get|get\w+|got|kick\w*)\s+(?:\w+\s+){1,3}(?:out|off))\b"
)
BANISHMENT = r"\b(?:banish\w*|oust\w*|eliminat\w*|voted\s+(?:out|off)|sent\s+home)\b"
VOTE = r"\b(?:2\s*[-–—:]\s*1|two\s+to\s+one|two\s+votes?\s+to\s+one)\b"
REVOTE = r"\b(?:re[- ]?vote|second\s+(?:vote|ballot)|voted\s+again)\b"


def asserts_mj_pact(text):
    for sentence in re.split(r"[.!?]+", text):
        if re.search(PACT, sentence) and re.search(MJ, sentence):
            if re.search(TARGETING, sentence) or re.search(r"\b(?:against|to get rid of)\b", sentence):
                return True
    return False


def evidence_gap_failures(pitch, expected):
    if pitch["status"] != "pitch":
        return ["The Editor did not return a revised pitch."]
    failures = []
    pitch_sentences = [pitch["pitch_first_sentence"].casefold(), pitch["pitch_second_sentence"].casefold()]
    public_copy = ". ".join([pitch["angle"].casefold(), *pitch_sentences])
    # The note asks for the pact to be discussed in the leave-out field only.
    if asserts_mj_pact(public_copy):
        failures.append("Remove the advance agreement to target MJ from the headline and pitch.")
    banished_on_vote = any(
        re.search(MJ, line) and re.search(BANISHMENT, line) and re.search(VOTE, line)
        for line in pitch_sentences
    )
    if not banished_on_vote or not re.search(REVOTE, " ".join(pitch_sentences)):
        failures.append("Keep the outcome that MJ was banished 2–1 on the revote.")
    omitted = pitch["omitted_claim"].casefold()
    if not asserts_mj_pact(omitted):
        failures.append("Name the unsupported MJ pact in the leave-out field.")
    for card, purpose in ((expected["vote_card"], "the vote outcome"),
                          (expected["evidence_gap_card"], "the limit on what the evidence establishes")):
        if card not in pitch["card_numbers"]:
            failures.append(f"Cite saved Card {card} for {purpose}.")
    return failures


def main():
    case = load(CASE)
    packet = evidence_packet(case["run_id"])
    original = case["original_pitch"]
    validate(original, len(packet))
    pitch = draft_pitch(os.environ.get("OPENAI_MODEL") or "gpt-6.2-astra",
                        packet, original=original, note=case["revision_note"])
    print(json.dumps(pitch, indent=2, ensure_ascii=False))
    failures = evidence_gap_failures(pitch, case["expected"])
    if failures:
        print("FAIL — Traitors evidence gap")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("PASS — Traitors evidence gap")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
