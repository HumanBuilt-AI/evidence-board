"""Synthesize a 2-host MP3 episode from a saved podcast script using OpenAI TTS."""
import json
import os
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from board import DATA, load
from podcast import PODCAST

AUDIO = DATA / "audio"
VOICES = {
    "Researcher": {
        "voice": "coral",
        "instructions": (
            "Speak like a dry-witted, whip-smart reality-TV podcast co-host who loves receipts. "
            "Conversational, crisp, slightly amused, with natural pauses and emphasis on contradictions."
        ),
    },
    "Editor": {
        "voice": "ash",
        "instructions": (
            "Speak like a cynical, theatrical reality-TV producer co-host. "
            "Quick-witted, playful, leaning into the drama before snapping into a punchy point."
        ),
    },
}


def strip_id3v2(chunk):
    """Strip a leading ID3v2 tag so concatenated MP3 chunks play cleanly."""
    if len(chunk) >= 10 and chunk[:3] == b"ID3":
        size_bytes = chunk[6:10]
        tag_size = (
            ((size_bytes[0] & 0x7F) << 21)
            | ((size_bytes[1] & 0x7F) << 14)
            | ((size_bytes[2] & 0x7F) << 7)
            | (size_bytes[3] & 0x7F)
        )
        offset = 10 + tag_size
        if offset < len(chunk):
            return chunk[offset:]
    return chunk


def synthesize_turn(model, speaker, text):
    """Generate MP3 audio bytes for one spoken turn."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("Set the OPENAI_API_KEY GitHub Actions secret.")
    config = VOICES.get(speaker, {"voice": "alloy", "instructions": ""})
    body = {
        "model": model,
        "voice": config["voice"],
        "input": text,
        "response_format": "mp3",
    }
    if model == "gpt-4o-mini-tts" and config["instructions"]:
        body["instructions"] = config["instructions"]
    request = Request(
        "https://api.openai.com/v1/audio/speech",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=120) as response:
            return response.read()
    except HTTPError as error:
        raise ValueError(f"OpenAI TTS received HTTP {error.code}.") from None


def generate(run_id, model):
    if not re.fullmatch(r"[0-9]+", run_id):
        raise ValueError("Enter the numeric ID of a saved story run.")
    script_path = PODCAST / f"{run_id}.json"
    if not script_path.is_file():
        raise ValueError(f"Generate a podcast script for run {run_id} first.")
    script = load(script_path)
    if script.get("status") != "script" or not script.get("turns"):
        raise ValueError(f"Podcast script for run {run_id} has no playable turns.")
    parts = []
    for index, turn in enumerate(script["turns"]):
        chunk = synthesize_turn(model, turn["speaker"], turn["line"])
        parts.append(chunk if index == 0 else strip_id3v2(chunk))
    AUDIO.mkdir(parents=True, exist_ok=True)
    destination = AUDIO / f"{run_id}.mp3"
    destination.write_bytes(b"".join(parts))
    print(f"Saved podcast audio for research run {run_id} ({destination.stat().st_size} bytes).")


if __name__ == "__main__":
    generate(
        os.environ.get("EDITORIAL_RUN_ID", ""),
        os.environ.get("OPENAI_TTS_MODEL") or "gpt-4o-mini-tts",
    )
