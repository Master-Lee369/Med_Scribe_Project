import os
import tempfile
import speech_recognition as sr
from pydub import AudioSegment


def convert_to_wav(input_path: str) -> str:
    if input_path.lower().endswith(".wav"):
        return input_path

    audio = AudioSegment.from_file(input_path)
    wav_path = tempfile.mktemp(suffix=".wav")
    audio.export(wav_path, format="wav")
    return wav_path


def transcribe_audio(audio_path: str, language: str = "en-US") -> str:
    recognizer = sr.Recognizer()
    wav_path = convert_to_wav(audio_path)

    try:
        with sr.AudioFile(wav_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)

        return recognizer.recognize_google(audio_data, language=language)

    except sr.UnknownValueError:
        return ""

    except sr.RequestError:
        return ""

    finally:
        if wav_path != audio_path and os.path.exists(wav_path):
            os.remove(wav_path)