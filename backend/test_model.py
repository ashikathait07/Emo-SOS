from transformers import Wav2Vec2Processor, Wav2Vec2ForSequenceClassification

MODEL_NAME = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"

processor = Wav2Vec2Processor.from_pretrained(MODEL_NAME)
model = Wav2Vec2ForSequenceClassification.from_pretrained(MODEL_NAME)

print("✅ Model and processor loaded successfully")