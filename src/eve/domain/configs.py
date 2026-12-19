# eve/domain/voice/config.py
from dataclasses import dataclass

@dataclass(frozen=True)
class AudioConfig:
    sample_rate: int = 16000
    chunk_size: int = 4000
    channels: int = 1
    dtype: str = "int16"
    device: str | None = None       # None = устройство по умолчанию
    queue_size: int = 16

@dataclass(frozen=True)
class SttConfig:
    model_path: str
    sample_rate: int = 16000        # должен совпадать с AudioConfig

@dataclass(frozen=True)
class TtsConfig:
    model_path: str | None = None
    enabled: bool = False
    blocking: bool = True

@dataclass(frozen=True)
class VoiceConfig:
    wake_word: str = "ева"
    wake_threshold: float = 0.75
    wake_cooldown_sec: float = 2.0
    command_start_timeout_sec: float = 5.0
    command_end_silence_sec: float = 1.5