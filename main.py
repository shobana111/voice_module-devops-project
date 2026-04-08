from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import whisper
import shutil
import os
import pyttsx3
import uuid

app = FastAPI()


model = whisper.load_model("base")

UPLOAD_FOLDER = "audio"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = model.transcribe(file_path)
    text = result["text"]

    os.remove(file_path)

    return {"transcription": text}


@app.get("/speak")
async def speak_question(text: str):
    output_file = f"audio/question_{uuid.uuid4()}.wav"

    engine = pyttsx3.init()
    engine.setProperty("rate", 150)
    engine.setProperty("volume", 1.0)
    engine.save_to_file(text, output_file)
    engine.runAndWait()

    return FileResponse(output_file, media_type="audio/wav")