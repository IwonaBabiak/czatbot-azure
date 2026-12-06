"""Rozpoznawanie mowy z pliku WAV – jedna wypowiedź (recognize_once)."""
import os
import sys

import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

load_dotenv()

file_name = sys.argv[1] if len(sys.argv) > 1 else "probka.wav"

speech_config = speechsdk.SpeechConfig(
    subscription=os.environ["SPEECH_KEY"],
    endpoint=os.environ["SPEECH_ENDPOINT"],
)
speech_config.speech_recognition_language = "pl-PL"

audio_config = speechsdk.audio.AudioConfig(filename=file_name)
recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

print(f"Rozpoznaję plik {file_name}...")
result = recognizer.recognize_once_async().get()

if result.reason == speechsdk.ResultReason.RecognizedSpeech:
    print(f"Rozpoznano: {result.text}")
elif result.reason == speechsdk.ResultReason.NoMatch:
    print("Nie rozpoznano mowy.")
elif result.reason == speechsdk.ResultReason.Canceled:
    details = result.cancellation_details
    print(f"Rozpoznawanie anulowane: {details.reason}")
    if details.reason == speechsdk.CancellationReason.Error:
        print(f"Szczegóły błędu: {details.error_details}")
