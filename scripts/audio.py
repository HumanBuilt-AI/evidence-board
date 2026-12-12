"""Synthesize a 2-host MP3 episode from a saved podcast script (ElevenLabs Dialogue or OpenAI TTS)."""
import argparse
import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from board import DATA, load
from podcast import PODCAST

AUDIO = DATA / "audio"
ELEVENLABS_DIALOGUE_URL = "https://api.elevenlabs.io/v1/text-to-dialogue"
DEFAULT_ELEVENLABS_MODEL = "eleven_v3"
DEFAULT_OUTPUT_FORMAT = "mp3_44100_128"
DEFAULT_STABILITY = 0.30
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
ELEVENLABS_VOICES = {
    "Researcher": "1SM7GgM6IMuvQlz2BwM3",  # The Researcher
    "Editor": "f1FbEx0BXrcIZphRWWmL",      # The Editor
}
OPENAI_VOICES = {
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


def resolve_elevenlabs_voices(researcher_voice=None, editor_voice=None):
    """Resolve Researcher and Editor voice IDs from CLI args, env vars, or defaults."""
    return {
        "Researcher": researcher_voice or os.environ.get("ELEVENLABS_RESEARCHER_VOICE_ID") or ELEVENLABS_VOICES["Researcher"],
        "Editor": editor_voice or os.environ.get("ELEVENLABS_EDITOR_VOICE_ID") or ELEVENLABS_VOICES["Editor"],
    }


def normalize_turns(turns, valid_speakers):
    """Validate and clean script turns before sending them to a TTS provider."""
    cleaned = []
    for index, turn in enumerate(turns, start=1):
        speaker = (turn.get("speaker") or "").strip()
        line = (turn.get("line") or "").strip()
        if speaker not in valid_speakers:
            raise ValueError(f"Turn {index} has unsupported speaker {speaker!r}.")
        if line:
            cleaned.append({"speaker": speaker, "line": line})
    if not cleaned:
        raise ValueError("Podcast script has no non-empty spoken turns.")
    return cleaned


def _parse_unit_float(raw, name, default=None):
    if raw is None or raw == "":
        return default
    value = float(raw)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0.0 and 1.0 (got {value}).")
    return value


def build_dialogue_payload(turns, voice_map, model_id, stability=None, similarity_boost=None):
    """Build the ElevenLabs Text-to-Dialogue request payload."""
    settings = {
        "stability": stability if stability is not None else _parse_unit_float(
            os.environ.get("ELEVENLABS_STABILITY"), "ELEVENLABS_STABILITY", DEFAULT_STABILITY
        ),
    }
    sim = similarity_boost if similarity_boost is not None else _parse_unit_float(
        os.environ.get("ELEVENLABS_SIMILARITY_BOOST"), "ELEVENLABS_SIMILARITY_BOOST", None
    )
    if sim is not None:
        settings["similarity_boost"] = sim
    return {
        "inputs": [{"text": turn["line"], "voice_id": voice_map[turn["speaker"]]} for turn in turns],
        "model_id": model_id,
        "settings": settings,
    }


def post_json_with_retry(url, headers, body, timeout=180, retries=2, backoff=2.0):
    """POST JSON and retry transient 429/5xx or network errors with exponential backoff."""
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    for attempt in range(retries + 1):
        request = Request(url, data=payload, headers=headers, method="POST")
        try:
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except HTTPError as error:
            detail = ""
            try:
                detail = error.read().decode("utf-8", errors="ignore")[:300]
            except Exception:
                pass
            if error.code in RETRYABLE_STATUS_CODES and attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            raise ValueError(f"ElevenLabs Text-to-Dialogue received HTTP {error.code}: {detail}".strip()) from None
        except URLError as error:
            if attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            raise ValueError(f"ElevenLabs Text-to-Dialogue network error: {error.reason}") from None


def synthesize_elevenlabs_dialogue(turns, model_id, researcher_voice=None, editor_voice=None):
    """Generate a continuous multi-speaker MP3 via ElevenLabs Text-to-Dialogue."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise ValueError("Set the ELEVENLABS_API_KEY GitHub Actions secret.")
    voice_map = resolve_elevenlabs_voices(researcher_voice, editor_voice)
    cleaned_turns = normalize_turns(turns, set(voice_map))
    body = build_dialogue_payload(cleaned_turns, voice_map, model_id)
    output_format = os.environ.get("ELEVENLABS_OUTPUT_FORMAT") or DEFAULT_OUTPUT_FORMAT
    url = f"{ELEVENLABS_DIALOGUE_URL}?{urlencode({'output_format': output_format})}"
    headers = {
        "xi-api-key": key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    return post_json_with_retry(url, headers, body)


def strip_stage_tags(text):
    """Remove ElevenLabs bracketed audio tags when rendering plain TTS."""
    return re.sub(r"\s*\[[^\]]+\]\s*", " ", text).strip()


def synthesize_openai_turn(model, speaker, text):
    """Generate MP3 audio bytes for one spoken turn via OpenAI TTS."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("Set ELEVENLABS_API_KEY or OPENAI_API_KEY in GitHub Actions secrets.")
    config = OPENAI_VOICES.get(speaker, {"voice": "alloy", "instructions": ""})
    body = {
        "model": model,
        "voice": config["voice"],
        "input": strip_stage_tags(text),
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


def generate(run_id, model=None, researcher_voice=None, editor_voice=None):
    if not re.fullmatch(r"[0-9]+", run_id):
        raise ValueError("Enter the numeric ID of a saved story run.")
    script_path = PODCAST / f"{run_id}.json"
    if not script_path.is_file():
        raise ValueError(f"Generate a podcast script for run {run_id} first.")
    script = load(script_path)
    if script.get("status") != "script" or not script.get("turns"):
        raise ValueError(f"Podcast script for run {run_id} has no playable turns.")

    if os.environ.get("ELEVENLABS_API_KEY"):
        eleven_model = model or os.environ.get("ELEVENLABS_MODEL_ID") or DEFAULT_ELEVENLABS_MODEL
        audio_bytes = synthesize_elevenlabs_dialogue(
            script["turns"],
            eleven_model,
            researcher_voice=researcher_voice,
            editor_voice=editor_voice,
        )
    else:
        openai_model = model or os.environ.get("OPENAI_TTS_MODEL") or "gpt-4o-mini-tts"
        parts = []
        for index, turn in enumerate(normalize_turns(script["turns"], set(OPENAI_VOICES))):
            chunk = synthesize_openai_turn(openai_model, turn["speaker"], turn["line"])
            parts.append(chunk if index == 0 else strip_id3v2(chunk))
        audio_bytes = b"".join(parts)

    AUDIO.mkdir(parents=True, exist_ok=True)
    destination = AUDIO / f"{run_id}.mp3"
    destination.write_bytes(audio_bytes)
    print(f"Saved podcast audio for research run {run_id} ({destination.stat().st_size} bytes).")


def parse_args(argv=None):
    """Parse CLI arguments for local or CI audio synthesis."""
    parser = argparse.ArgumentParser(description="Synthesize Evidence Board podcast audio.")
    parser.add_argument("run_id", nargs="?", default=os.environ.get("EDITORIAL_RUN_ID", ""))
    parser.add_argument("--model", default=None, help="Override TTS/Dialogue model ID.")
    parser.add_argument("--researcher-voice", default=None, help="Override Researcher ElevenLabs voice ID.")
    parser.add_argument("--editor-voice", default=None, help="Override Editor ElevenLabs voice ID.")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    generate(
        args.run_id,
        model=args.model,
        researcher_voice=args.researcher_voice,
        editor_voice=args.editor_voice,
    )
