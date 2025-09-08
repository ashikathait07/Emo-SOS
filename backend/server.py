import os
import time
import sounddevice as sd
import soundfile as sf
import psycopg2
import torch
from urllib.parse import urlparse
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForSequenceClassification
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# -------------------- Database Config via URL --------------------
DATABASE_URL = "postgresql://postgres:Sih%402025@db.ywmbmspdxxqykxqjyazf.supabase.co:5432/postgres"

result = urlparse(DATABASE_URL)
DB_HOST = result.hostname
DB_PORT = result.port or 5432
DB_USER = result.username
DB_PASS = result.password
DB_NAME = result.path[1:]  # remove leading '/'

# -------------------- Load Emotion Model --------------------
MODEL_NAME = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)
model = Wav2Vec2ForSequenceClassification.from_pretrained(MODEL_NAME)
device = torch.device("cpu")
model.to(device)

# -------------------- FastAPI App --------------------
app = FastAPI()
tracking_started = False  # global flag

# Allow React Native / frontend app to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Helper Functions --------------------
def record_audio(filename="recording.wav", duration=30, samplerate=16000):
    """Record audio for a given duration"""
    print("🎙 Recording started...")
    recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype="float32")
    sd.wait()
    sf.write(filename, recording, samplerate)
    print("✅ Recording saved:", filename)
    return filename

def analyze_emotion(filename):
    """Detect emotion from audio"""
    speech, sr = sf.read(filename)

    if len(speech.shape) > 1:
        speech = speech.mean(axis=1)

    inputs = feature_extractor(speech, sampling_rate=sr, return_tensors="pt", padding=True)
    inputs = {key: val.to(device) for key, val in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits

    predicted_id = torch.argmax(logits, dim=-1).item()
    emotion = model.config.id2label[predicted_id]
    print("🧠 Detected Emotion:", emotion)
    return emotion

def update_user_emotion(user_id, emotion):
    """Update emotion in PostgreSQL"""
    try:
        with psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            sslmode='require'
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE users SET emotion_status = %s WHERE user_id = %s",
                    (emotion, user_id)
                )
                conn.commit()
        print("✅ Emotion updated in DB")
    except Exception as e:
        print("❌ DB Error:", e)

def recordAndDetectEmotion():
    """Main loop: record → detect → update → delete"""
    user_id = 1  # User ID to track
    while True:
        filename = "temp_recording.wav"
        record_audio(filename, duration=30)
        emotion = analyze_emotion(filename)
        update_user_emotion(user_id, emotion)
        os.remove(filename)
        print(" Waiting 1 min for next recording")
