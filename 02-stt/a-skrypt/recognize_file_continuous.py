"""Rozpoznawanie mowy z pliku WAV – cały plik (rozpoznawanie ciągłe)."""
import os
import sys
import threading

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

sentences = []
done = threading.Event()


def on_recognized(evt: speechsdk.SpeechRecognitionEventArgs) -> None:
    if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"  fragment: {evt.result.text}")
        sentences.append(evt.result.text)


def on_canceled(evt: speechsdk.SpeechRecognitionCanceledEventArgs) -> None:
    if evt.cancellation_details.reason == speechsdk.CancellationReason.Error:
        print(f"Błąd: {evt.cancellation_details.error_details}")
    done.set()


recognizer.recognized.connect(on_recognized)
recognizer.canceled.connect(on_canceled)
recognizer.session_stopped.connect(lambda evt: done.set())

print(f"Rozpoznaję plik {file_name}...")
recognizer.start_continuous_recognition()
done.wait()
recognizer.stop_continuous_recognition()

print(f"\nCały tekst: {' '.join(sentences)}")
