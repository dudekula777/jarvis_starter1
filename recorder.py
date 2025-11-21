import os, subprocess, shutil
from dotenv import load_dotenv
load_dotenv()

PICOVOICE_ACCESSKEY = os.getenv("WAKEWORD_ACCESSKEY")
FASTAPI_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000/ask")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

import sounddevice as sd
import soundfile as sf
import numpy as np
import requests

try:
    import pvporcupine
except ImportError:
    pvporcupine = None
    print("Warning: pvporcupine not installed. Wake word disabled.")

SAMPLE_RATE = 16000
CHANNELS = 1


def record_to_file(filename, duration=5):
    """Record audio to a WAV file."""
    frames = []

    def callback(indata, frame_count, time_info, status):
        frames.append(indata.copy())

    print("🎤 Recording...")
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS, callback=callback):
        sd.sleep(int(duration * 1000))

    audio = np.concatenate(frames, axis=0)
    sf.write(filename, audio, SAMPLE_RATE)
    return filename


def listen_for_wakeword():
    if pvporcupine is None:
        print("Wakeword disabled.")
        return

    print("🔍 Listening for wake word: picovoice")
    porcupine = pvporcupine.create(access_key=PICOVOICE_ACCESSKEY, keywords=["picovoice"])

    with sd.InputStream(samplerate=porcupine.sample_rate, channels=1, dtype="int16") as stream:
        while True:
            pcm = stream.read(porcupine.frame_length)[0]
            result = porcupine.process(pcm)
            if result >= 0:
                print("🟢 Wake word detected!")
                return


def transcribe_file(path):
    """Transcribe using whisper.cpp or OpenAI fallback."""

    # whisper.cpp support
    if shutil.which("whisper.cpp") or shutil.which("whisper"):
        binary = shutil.which("whisper.cpp") or shutil.which("whisper")
        cmd = [binary, "-m", "models/ggml-base.en.bin", "-f", path]
        try:
            subprocess.check_output(cmd, stderr=subprocess.STDOUT)
            txtfile = path + ".txt"
            if os.path.exists(txtfile):
                return open(txtfile).read().strip()
        except Exception as e:
            print("whisper.cpp failed:", e)

    # OpenAI fallback
    if OPENAI_API_KEY:
        import openai
        openai.api_key = OPENAI_API_KEY
        with open(path, "rb") as f:
            result = openai.Audio.transcribe("gpt-4o-transcribe", f)
        return result.get("text", "")

    raise RuntimeError("No transcription method available.")


def send_to_server(text):
    try:
        r = requests.post(FASTAPI_URL, json={"text": text})
        return r.json()
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    while True:
        listen_for_wakeword()

        wav = "/tmp/jarvis_input.wav"
        record_to_file(wav)

        print("Transcribing...")
        try:
            text = transcribe_file(wav)
            print("You said:", text)

            response = send_to_server(text)
            print("Server:", response)

            if isinstance(response, dict) and response.get("tts_wav"):
                if os.path.exists(response["tts_wav"]):
                    subprocess.run(["afplay", response["tts_wav"]])

        except Exception as e:
            print("Error:", e)
