import os
import tempfile
import logging
import torch
import torchaudio
import numpy as np
from flask import Flask, render_template, request, jsonify
from transformers import pipeline

# ----------------- Logging -----------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="static", template_folder="templates")
pipe = None

# ----------------- Load Hugging Face Whisper Tiny (CPU-compatible) -----------------
try:
    model_id = "openai/whisper-tiny.en"  # Hugging Face Tiny Whisper model
    pipe = pipeline(
        task="automatic-speech-recognition",
        model=model_id,
        device="cpu"  # CPU only
    )
    logger.info("✅ Whisper Tiny.en model loaded successfully (TorchCodec-free)")

except Exception as e:
    logger.error(f"❌ Failed to load model: {str(e)}", exc_info=True)
    pipe = None

# ----------------- Allowed audio formats -----------------
ALLOWED_EXTENSIONS = {"wav", "mp3", "m4a", "ogg", "webm", "flac"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# ----------------- Routes -----------------
@app.route("/")
def index():
    # Use your existing index.html
    return render_template("index.html")

@app.route("/transcribe", methods=["POST"])
def transcribe():
    if pipe is None:
        return jsonify({"error": "Model not loaded"}), 500

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file format"}), 400

    # ---------------- Save temp file ----------------
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        file.save(tmp.name)
        audio_path = tmp.name

    try:
        waveform, sample_rate = torchaudio.load(audio_path)

        # Convert to mono if needed
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        # Resample to 16kHz
        if sample_rate != 16000:
            waveform = torchaudio.functional.resample(waveform, sample_rate, 16000)
            sample_rate = 16000

        # Convert to numpy array
        audio_np = waveform.squeeze().cpu().numpy().astype(np.float32)
        audio_input = {"array": audio_np, "sampling_rate": sample_rate}

        # ---------------- Transcribe ----------------
        result = pipe(audio_input)
        transcription = result.get("text", "").strip()
        if not transcription:
            transcription = "[No speech detected]"

        return jsonify({"text": transcription})

    except Exception as e:
        logger.error("❌ Transcription failed", exc_info=True)
        return jsonify({"error": f"Transcription failed: {str(e)}"}), 500

    finally:
        if os.path.exists(audio_path):
            try:
                os.unlink(audio_path)
            except:
                pass

# ----------------- Run Flask -----------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
