from typing import Protocol, AsyncIterator
from dataclasses import dataclass


class AudioSource(Protocol):
    SAMPLE_RATE: int
    CHUNK_SIZE: int
    CHANNELS: int

    def stream(self) -> AsyncIterator[bytes]: 
        """ 
        использовать декоратор asynccontextmanager
        async with AudioSource().stream() as chunk: ...
        """
        ...


@dataclass(frozen=True)
class RecognitionUpdate:
    text: str
    is_final: bool   # True = endpoint достигнут, text — финальный


class SpeechRecogniser(Protocol):
    def feed(self, chunk: bytes) -> RecognitionUpdate | None:
        """Скормить чанк аудио. Вернуть update, если распознаватель
        произвёл новый текст (partial или final), иначе None."""
        ...

    def finalize(self) -> str:
        """Принудительно завершить распознавание и вернуть финальный текст."""
        ...

    def reset(self) -> None:
        """Сбросить состояние перед следующей репликой."""
        ...
