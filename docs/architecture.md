```mermiad 
    flowchart TB
    subgraph F["🌐 FRAMEWORKS & DRIVERS — самый нестабильный слой"]
        direction LR
        SD[sounddevice]
        OWW[openWakeWord]
        FW[faster-whisper]
        PIP[Piper / pyttsx3]
        OLL[Ollama HTTP]
        MCP[MCP transports]
        CYCLE["cycle.py<br/>(существующий)"]
        SM["servers_manager.py<br/>(существующий)"]
        LOG["eve.logger<br/>(существующий)"]
        CLI["main.py · CLI<br/>(argparse/rich)"]
        LOADER["eve.config.loader"]
        CFGJSON[eve_config.json]
    end

    subgraph A["🔌 INTERFACE ADAPTERS"]
        direction LR
        ASA[AudioSourceAdapter]
        WWA[WakeWordAdapter]
        STTA[STTAdapter]
        TTSA[TTSAdapter]
        LLMA[LLMAdapter]
        MCPA[MCPAdapter]
        LOGA[EveLoggerAdapter]
    end

    subgraph APP["⚙️ APPLICATION — use cases"]
        VC["VoiceCoordinator<br/>(state machine)"]
        VCH["VoiceCommandHandler"]
    end

    subgraph D["🎯 DOMAIN — самый стабильный слой"]
        direction LR
        STATE[AssistantState]
        CMD[VoiceCommand]
        CFG["VoiceConfig · AudioConfig<br/>SttConfig · TtsConfig"]
        PORTS["Ports (Protocol):<br/>AudioSource · WakeWordDetector<br/>SpeechRecognizer · TextToSpeech · Logger"]
    end

    %% композиция: main.py собирает всё вместе
    CLI --> VC
    CLI --> LOADER
    LOADER --> CFGJSON
    LOADER --> CFG

    %% application → domain
    VC --> STATE
    VC --> CMD
    VC --> CFG
    VC --> PORTS
    VCH --> PORTS

    %% адаптеры реализуют доменные порты (dashed = implements)
    ASA -.implements.-> PORTS
    WWA -.implements.-> PORTS
    STTA -.implements.-> PORTS
    TTSA -.implements.-> PORTS
    LOGA -.implements.-> PORTS

    %% адаптеры → внешние библиотеки
    ASA --> SD
    WWA --> OWW
    STTA --> FW
    TTSA --> PIP
    LLMA --> CYCLE
    MCPA --> SM
    LOGA --> LOG
    CYCLE --> OLL
    SM --> MCP
```mermaid