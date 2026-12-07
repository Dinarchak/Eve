```mermaid
flowchart TB
    subgraph F["🌐 FRAMEWORKS & DRIVERS — самый нестабильный слой"]
        direction LR
        SD["sounddevice"]
        OWW["openWakeWord"]
        FW["faster-whisper"]
        PIP["Piper / pyttsx3"]
        OLL["Ollama HTTP"]
        MCP["MCP transports"]
        CYCLE["cycle.py (существующий)"]
        SM["servers_manager.py (существующий)"]
        LOG["eve.logger (существующий)"]
        CLI["main.py · CLI (argparse/rich)"]
        LOADER["eve.config.loader"]
        CFGJSON["eve_config.json"]
    end

    subgraph A["🔌 INTERFACE ADAPTERS"]
        direction LR
        ASA["AudioSourceAdapter"]
        WWA["WakeWordAdapter"]
        STTA["STTAdapter"]
        TTSA["TTSAdapter"]
        LLMA["LLMAdapter"]
        MCPA["MCPAdapter"]
        LOGA["EveLoggerAdapter"]
    end

    subgraph APP["⚙️ APPLICATION — use cases"]
        VC["VoiceCoordinator (state machine)"]
        VCH["VoiceCommandHandler"]
    end

    subgraph D["🎯 DOMAIN — самый стабильный слой"]
        direction LR
        STATE["AssistantState"]
        CMD["VoiceCommand"]
        CFG["VoiceConfig · AudioConfig · SttConfig · TtsConfig"]
        PORTS["Ports (Protocol): AudioSource · WakeWordDetector · SpeechRecognizer · TextToSpeech · Logger"]
    end

    CLI --> VC
    CLI --> LOADER
    LOADER --> CFGJSON
    LOADER --> CFG

    VC --> STATE
    VC --> CMD
    VC --> CFG
    VC --> PORTS
    VCH --> PORTS

    ASA -.->|implements| PORTS
    WWA -.->|implements| PORTS
    STTA -.->|implements| PORTS
    TTSA -.->|implements| PORTS
    LOGA -.->|implements| PORTS

    ASA --> SD
    WWA --> OWW
    STTA --> FW
    TTSA --> PIP
    LLMA --> CYCLE
    MCPA --> SM
    LOGA --> LOG
    CYCLE --> OLL
    SM --> MCP
```