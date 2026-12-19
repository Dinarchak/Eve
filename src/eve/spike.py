import json
import queue
import sys
import time
import difflib

import sounddevice as sd
from vosk import Model, KaldiRecognizer, SetLogLevel
from enum import Enum, auto

import asyncio
from eve.main import Cycle


class States(Enum):
    IDLE = auto()
    LISCENING = auto()

# --- настройки ---------------------------------------------------------------
MODEL_PATH = r"D:\Projects\Eve\voice_models\vosk-model-small-ru-0.22"
SAMPLE_RATE = 16000
BLOCK_SIZE = 4000
COOLDOWN_SEC = 2.0
WAKE_TARGET = "ева"
WAKE_COOLDOWN = 2.0
COMMAND_START_TIMEOUT = 5.0
COMMAND_END_SILENCE = 1.5
# --- инициализация -----------------------------------------------------------
SetLogLevel(-1)

print("Загружаю модель Vosk...")
model = Model(MODEL_PATH)
print("Модель загружена.")
cycle = Cycle()

# ❗ БЕЗ ГРАММАТИКИ! Vosk будет распознавать всю речь
rec = KaldiRecognizer(model, SAMPLE_RATE)

audio_q: queue.Queue[bytes] = queue.Queue()

def audio_callback(indata, frames, time_info, status):
    if status:
        print(f"[audio] {status}", file=sys.stderr)
    audio_q.put(bytes(indata))

def is_command(word: str, wakeword: str, threshold=0.75):
    if word.startswith(wakeword):
            return True
    ratio = difflib.SequenceMatcher(None, word, wakeword).ratio()
        # print(f"DEBUG: {word} vs {target} = {ratio:.2f}")  # раскомментируйте для отладки
    print(ratio)
    if ratio >= threshold:
        return True

def is_contain_wakeword(text: str, target=WAKE_TARGET) -> bool:
    text = text.lower().strip()
    words = text.replace(",", "").replace(".", "").split()
    
    for word in words:
        if is_command(word, target):
            return True
    return False

def extract_command(text: str, wakeword: str=WAKE_TARGET):
    text = text.lower().strip()
    words = text.replace(",", "").replace(".", "").split()
    for i, word in enumerate(words):
        if is_command(word, wakeword, threshold=0.8):
            return ' '.join(words[i + 1:]).strip()
        
    return ""

last_trigger = 0.0
print("\n🎤 Слушаю... скажите 'Ева'. Ctrl+C — выход.\n")



async def main():
    state = States.IDLE
    buffer = []
    last_trigger = time.time()
    try:
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=BLOCK_SIZE,
            dtype="int16",
            channels=1,
            callback=audio_callback,
        ):
            while True:
                data = audio_q.get()
                now = time.time()
                ans = None

                if rec.AcceptWaveform(data):
                    # настала тишина
                    text = json.loads(rec.Result()).get('text', '').strip()  # взяли текст
                    wake_in_current_phrase = False

                    if state == States.IDLE:
                        if text and is_contain_wakeword(text):
                            if now - last_trigger < WAKE_COOLDOWN:
                                # конечная фраза слишком короткая, скорее всего это только слово активации
                                continue
                            last_trigger = now
                            command = extract_command(text)
                            if command:
                                ans = await cycle.iterate(command)
                                print(ans)
                                pass
                            else:
                                # прозвучала только команда активации, слушаем дальше
                                state = States.LISCENING
                                buffer = []
                    elif state == States.LISCENING:
                        if text:
                            buffer.append(text)
                            last_speech_at = now
                        else:
                            if buffer:
                                command = ' '.join(buffer).strip()
                                ans = await cycle.iterate(command)
                                print(ans)
                            buffer = []
                            state = States.IDLE

                else:
                    partial = json.loads(rec.PartialResult()).get('text', '').strip()
                    if partial:
                        last_speech_at = now

                if state == States.LISCENING:
                    if not buffer and now - last_speech_at > COMMAND_START_TIMEOUT:
                        state = States.IDLE

                    elif buffer and now - last_speech_at > COMMAND_END_SILENCE:
                        # речь была, но давно замолчали, а endpoint не сработал
                        command = " ".join(buffer).strip()
                        # отправить в цикл
                        ans = await cycle.iterate(command)
                        print(ans)
                        buffer = []
                        state = States.IDLE


                        

    
    except KeyboardInterrupt:
        print("\n\nОстановлено пользователем.")
    except Exception as e:
        print(f"\nОшибка: {e}", file=sys.stderr)
        raise

if __name__ == '__main__':
    asyncio.run(main())
