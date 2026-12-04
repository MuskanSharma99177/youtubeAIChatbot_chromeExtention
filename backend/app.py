import os
import re
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from services import build_index, answer, summarize, ContentUnavailable, transcribe_audio

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 24 * 1024 * 1024
origins = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "").split(",") if x.strip()]
CORS(app, origins=origins, allow_headers=["Content-Type", "Authorization"])
limiter = Limiter(get_remote_address, app=app, default_limits=["100 per day", "15 per minute"],
                  storage_uri=os.getenv("REDIS_URL", "memory://"))
log = logging.getLogger(__name__)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/chat")
@limiter.limit("10 per minute", override_defaults=False)
def chat():
    # Per-user OpenAI key (BYOK beta); never persist or log it.
    token = request.headers.get("Authorization", "")
    if not token.startswith("Bearer ") or not token[7:].strip() or len(token) > 512:
        return jsonify(error="Enter your OpenAI API key to continue."), 401
    key = token[7:].strip()
    if request.content_length and request.content_length > 1024 * 1024:
        return jsonify(error="Chat payload too large."), 413
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Invalid JSON"), 400
    video_id = data.get("videoId")
    message = data.get("message", "")
    supplied = data.get("transcript", "")
    mode = data.get("mode", "chat")
    history = data.get("history", [])
    language = data.get("language", "auto")
    if not isinstance(language, str) or not re.fullmatch(r"auto|[a-zA-Z]{2,3}(?:-[a-zA-Z]{2,8})?", language):
        return jsonify(error="Invalid caption language."), 400
    if not isinstance(video_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        return jsonify(error="Invalid video ID"), 400
    if not isinstance(message, str) or len(message) > 2000 or (mode == "chat" and not message.strip()):
        return jsonify(error="Enter a question of up to 2000 characters."), 400
    if not isinstance(supplied, str) or len(supplied) > 200000:
        return jsonify(error="Transcript exceeds 200000 characters."), 400
    if mode not in ("chat", "summary", "notes", "quiz"):
        return jsonify(error="Invalid mode"), 400
    if not isinstance(history, list):
        return jsonify(error="Invalid history"), 400
    history = [x for x in history[-6:] if isinstance(x, dict) and x.get("role") in ("user", "assistant")
               and isinstance(x.get("text"), str)]
    try:
        index = build_index(video_id, supplied, key, language)
        result = answer(index, message, history, key) if mode == "chat" else summarize(index, mode, key)
        return jsonify(result)
    except ContentUnavailable as exc:
        return jsonify(error=str(exc)), 422
    except Exception as exc:
        log.warning("Request failed: %s", type(exc).__name__)
        return jsonify(error="Processing failed. Check your API key, quota, and try again."), 502

@app.post("/api/transcribe")
@limiter.limit("2 per minute", override_defaults=False)
def transcribe():
    token = request.headers.get("Authorization", "")
    if not token.startswith("Bearer ") or not token[7:].strip() or len(token) > 512:
        return jsonify(error="API key required."), 401
    if request.form.get("authorized") != "yes":
        return jsonify(error="Confirm you have permission to process the audio."), 400
    audio = request.files.get("audio")
    if not audio or not audio.filename:
        return jsonify(error="Select an audio file."), 400
    try:
        return jsonify(transcript=transcribe_audio(audio, token[7:].strip()))
    except ContentUnavailable as exc:
        return jsonify(error=str(exc)), 422
    except Exception as exc:
        log.warning("Transcription failed: %s", type(exc).__name__)
        return jsonify(error="Transcription failed. Check the format, API key and quota."), 502

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File or request is too large."), 413

@app.errorhandler(429)
def limited(_):
    return jsonify(error="Too many requests. Please retry later."), 429

if __name__ == "__main__":
    app.run(port=5000, debug=False)
