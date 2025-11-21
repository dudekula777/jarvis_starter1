import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import openai
try:
    from TTS.api import TTS
except Exception:
    TTS = None
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TTS_MODEL = os.getenv("TTS_MODEL", "tts_models/en/ljspeech/tacotron2-DDC")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
app = FastAPI(title="Jarvis-starter API")
try:
    tts = TTS(TTS_MODEL) if TTS else None
except Exception as e:
    print("TTS init error:", e)
    tts = None
class AskRequest(BaseModel):
    text: str
    call_action: bool = False
@app.post("/ask")
def ask(req: AskRequest):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    messages = [
        {"role":"system","content":"You are Jarvis, a helpful assistant. For actions reply with 'ACTION: {...}' JSON."},
        {"role":"user","content":req.text}
    ]
    resp = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=messages,
        max_tokens=300,
        temperature=0.2
    )
    answer_text = resp.choices[0].message['content'].strip()
    # Action handling (naive)
    if req.call_action and answer_text.startswith("ACTION:"):
        import json, actions
        try:
            action_json = answer_text[len("ACTION:"):].strip()
            aj = json.loads(action_json)
            result = actions.execute(aj)
            return {"type":"action","action":aj,"result":result}
        except Exception as e:
            return {"error":"invalid action JSON","raw":answer_text,"exc":str(e)}
    wav_path = None
    if tts:
        try:
            wav_path = "/tmp/jarvis_tts.wav"
            tts.tts_to_file(text=answer_text, file_path=wav_path)
        except Exception as e:
            print("TTS failed:", e)
            wav_path = None
    return {"type":"reply","text":answer_text,"tts_wav":wav_path}
