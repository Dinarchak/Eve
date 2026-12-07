┌─────────────────────────────────────────────────────────────────────────┐
│  FRAMEWORKS & DRIVERS (самый нестабильный, конкретный слой)             │
│                                                                         │
│  sounddevice · openWakeWord · faster-whisper · Piper/pyttsx3            │
│  Ollama HTTP · MCP transports · CLI (argparse/rich)                     │
│  eve.logger  (EveLogger, EveLoggerFactory, FileHandler, …)              │
│  stdlib logging · сторонние библиотеки, пишущие в logging/stderr        │
│                                                                         │
│  eve.config.loader  (load_voice_config, load_ollama_config, …)          │
│  eve.config.llm.OllamaConfig     eve.config.mcp.McpConfig               │
│  eve.config.logging.LoggingConfig                                       │
│  eve_config.json · переменные окружения (os.environ) · pathlib          │
│                                                                         │
│  *EveLoggerFactory.setup() и load_*_config() вызываются ТОЛЬКО здесь*   │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │ реализует порты, объявленные внутри
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  INTERFACE ADAPTERS (адаптеры)                                          │
│                                                                         │
│  AudioSourceAdapter   WakeWordAdapter   STTAdapter   TTSAdapter         │
│  LLMAdapter (→ cycle.py)              MCPAdapter (→ servers_manager.py) │
│  EveLoggerAdapter (→ EveLogger)  ← реализует доменный порт Logger       │
│                                                                         │
│  *преобразуют внешние форматы в формат, удобный для Use Cases*          │
│  *принимают VoiceConfig / OllamaConfig / … через конструктор*           │
│  *никогда не вызывают load_*_config() сами*                             │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │ зависит от абстракций Application
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  APPLICATION (use cases / координация)                                  │
│                                                                         │
│  VoiceCoordinator (state machine)                                       │
│  VoiceCommandHandler (сценарий: wake → record → STT → LLM → TTS)        │
│                                                                         │
│  Зависит только от портов (Protocol), объявленных здесь или в Domain.   │
│  Логгер и конфиг приходят через конструктор:                            │
│     Logger          — никогда не импортирует EveLogger/Factory          │
│     VoiceConfig     — никогда не импортирует eve.config.loader / json   │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  DOMAIN (самый стабильный, абстрактный слой)                            │
│                                                                         │
│  AssistantState (enum)          VoiceCommand (dataclass)                │
│  Схемы конфига голосового слоя (только dataclass, без I/O):             │
│     VoiceConfig · AudioConfig · SttConfig · TtsConfig                   │
│                                                                         │
│  Порты: SpeechRecognizer, TextToSpeech, WakeWordDetector,               │
│         AudioSource, Logger  ← только Protocol, без импортов stdlib     │
│                                                                         │
│  Не знает ни о sounddevice, ни о faster-whisper, ни об Ollama,          │
│  ни о EveLogger / EveLoggerFactory,                                     │
│  ни о eve.config.loader / json / os.environ.                            │
└─────────────────────────────────────────────────────────────────────────┘