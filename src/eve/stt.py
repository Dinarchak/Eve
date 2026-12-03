from __future__ import annotations

import wave
from pathlib import Path

import pyaudio
import speech_recognition as sr

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
REC_SECONDS = 5
OUTPUT = "output.wav"


def record_wav(
    path: str | Path = OUTPUT,
    seconds: float = REC_SECONDS,
    rate: int = RATE,
    channels: int = CHANNELS,
    chunk: int = CHUNK,
    fmt: int = FORMAT,
) -> Path:
    """Пишет моно-PCM WAV и возвращает путь к файлу."""
    p = pyaudio.PyAudio()
    try:
        sample_width = p.get_sample_size(fmt)          # до terminate()
        stream = p.open(
            format=fmt, channels=channels, rate=rate,
            input=True, frames_per_buffer=chunk,
        )
        try:
            print("rec")
            n = int(rate * seconds / chunk)
            frames = [stream.read(chunk) for _ in range(n)]
            print("done")
        finally:
            stream.stop_stream()
            stream.close()
    finally:
        p.terminate()

    out = Path(path)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(sample_width)
        w.setframerate(rate)
        w.writeframes(b"".join(frames))
    return out


def transcribe(audio, language: str = "ru-RU") -> str:
    """audio: путь к WAV, sr.WavFile или sr.AudioData. Возвращает текст."""
    r = sr.Recognizer()

    if isinstance(audio, sr.AudioData):
        return r.recognize_google(audio, language=language)

    if isinstance(audio, (str, Path)):
        with sr.WavFile(str(audio)) as source:
            audio_data = r.record(source)
    elif isinstance(audio, sr.AudioSource):
        with audio as source:
            audio_data = r.record(source)
    else:
        raise TypeError(f"Неподдерживаемый тип аудио: {type(audio)!r}")

    return r.recognize_google(audio_data, language=language)


if __name__ == "__main__":
    wav_path = record_wav()          # записали 5 секунд
    print(transcribe(wav_path))      # распознали