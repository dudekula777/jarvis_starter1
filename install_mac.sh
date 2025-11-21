#!/usr/bin/env bash
set -e
echo "Installer: installing brew packages and python venv"
if ! command -v brew >/dev/null 2>&1; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi
brew update
brew install ffmpeg || true
brew install whisper-cpp || true
brew install mosquitto || true
PYTHON_BIN=python3
if ! command -v $PYTHON_BIN >/dev/null 2>&1; then
  brew install python
fi
PROJECT_DIR="$(pwd)"
$PYTHON_BIN -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install fastapi uvicorn paho-mqtt openai sounddevice numpy pyttsx3 pvporcupine TTS python-dotenv soundfile requests
echo "Created .venv and installed Python packages. Edit .env to add real keys."
