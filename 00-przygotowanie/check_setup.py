"""Sprawdza, czy środowisko jest gotowe do kursu.

1. wersja Pythona,
2. czy działa środowisko wirtualne (venv),
3. czy plik .env został znaleziony i ma klucz Speech,
4. czy klucz działa (pytamy usługę Speech o listę polskich głosów).
"""
import os
import sys

from dotenv import find_dotenv, load_dotenv

ok = True


def report(passed: bool, message: str) -> None:
    global ok
    ok = ok and passed
    print(("[OK]   " if passed else "[BŁĄD] ") + message)


# 1. Wersja Pythona
version = f"{sys.version_info.major}.{sys.version_info.minor}"
report(sys.version_info[:2] == (3, 12), f"Python {version} (oczekiwany 3.12)")

# 2. Środowisko wirtualne: w venv sys.prefix wskazuje na folder .venv
report(sys.prefix != sys.base_prefix, f"środowisko wirtualne: {sys.prefix}")

# 3. Plik .env
env_path = find_dotenv(usecwd=True)
report(bool(env_path), f"plik .env: {env_path or 'nie znaleziono'}")
load_dotenv(env_path)

# Sprawdzenie .gitignore w folderze projektu (tam, gdzie leży .env)
if env_path:
    project_dir = os.path.dirname(env_path)
    gitignore_path = os.path.join(project_dir, ".gitignore")
    if os.path.isfile(gitignore_path):
        with open(gitignore_path, encoding="utf-8") as f:
            lines = [line.strip() for line in f]
        has_env_rule = ".env" in lines
        report(
            has_env_rule,
            ".gitignore istnieje i zawiera wpis .env"
            if has_env_rule
            else ".gitignore istnieje, ale brakuje wpisu .env",
        )
    else:
        report(False, f"brak pliku .gitignore w {project_dir}")

key = os.getenv("SPEECH_KEY", "")
endpoint = os.getenv("SPEECH_ENDPOINT", "")
# Klucza nigdy nie wypisujemy w całości: pokazujemy tylko 4 ostatnie znaki.
masked = f"{'*' * 8}{key[-4:]}" if len(key) > 8 else "brak"
report(len(key) > 8 and "wklej" not in key, f"SPEECH_KEY: {masked}")
report(endpoint.startswith("https://"), f"SPEECH_ENDPOINT: {endpoint or 'brak'}")

# 4. Test połączenia z usługą Speech
if ok:
    import azure.cognitiveservices.speech as speechsdk

    config = speechsdk.SpeechConfig(subscription=key, endpoint=endpoint)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=config, audio_config=None)
    result = synthesizer.get_voices_async("pl-PL").get()
    if result.reason == speechsdk.ResultReason.VoicesListRetrieved:
        report(True, f"usługa Speech odpowiada: {len(result.voices)} polskich głosów")
    else:
        report(False, f"usługa Speech: {result.error_details}")

print("\nWszystko gotowe!" if ok else "\nPopraw błędy powyżej i uruchom skrypt ponownie.")
