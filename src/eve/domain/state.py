from enum import Enum, auto
from dataclasses import dataclass

# по умолчанию, в случае ошибки переходим в состояние IDLE
# но в случаю ошибки в состоянии  THINKING(модель или MCP упали, цикл слишком долгий)
# перейти в состояние ANSWERING, сообщить об ошибке и перейти в IDLE

class AgentStates(Enum):
    IDLE = auto()  # ждет команду активации
    LISTENING = auto()  # слушает команду
    THINKING = auto()  # работает цикл
    ANSWERING = auto()  # ответчает на вопрос

@dataclass(frozen=True)
class VoiceCommand:
    text: str
