from pydantic import BaseModel
from enum import Enum
import os
from ollama import chat
from eve.servers_manager import build_group
from contextlib import AsyncExitStack
from eve.logger import EveLoggerFactory
from eve.settings import settings
import json


class Roles(Enum):
    SYS = 'system'
    USER = 'user'
    ASS = 'assistant'
    TOOL = 'tool'

class Message(BaseModel):
    role: Roles
    content: str

class Cycle:
    def __init__(self):

        EveLoggerFactory.setup(
            level='info',
            output='file',
            file=f'messages_history_{len(os.listdir(settings.logs_base_path)) + 1}.jsonl',
            json_format=True,
            fmt="[{level}] {time} | {message}"
        )

        self.messages = []
        self.logger = EveLoggerFactory.get('Messages')

    async def iterate(self, user_text: str) -> str | None:
        async with AsyncExitStack() as stack:
            group, tools = await build_group(stack)

            if user_text in ("/quit", "/exit"):
                return None

            self.messages.append({"role": "user", "content": user_text})
            self.logger.info(json.dumps(self.messages[-1]))
            messages_written = len(self.messages)

            for _ in range(8):                      # лимит внутреннего цикла
                resp = chat(model="qwen2.5:7b", messages=self.messages, tools=tools)
                self.messages.append(resp.message.model_dump())

                if not resp.message.tool_calls:
                    return resp.message.content

                for call in resp.message.tool_calls:
                    try:
                        result = await group.call_tool(
                            call.function.name, call.function.arguments,
                        )
                        content = "\n".join(
                            b.text for b in result.content if b.type == "text"
                        )
                    except Exception as e:
                        content = f"ERROR: {type(e).__name__}: {e}"

                    self.messages.append({
                        "role": "tool",
                        "tool_name": call.function.name,
                        "content": content,
                    })

                    for message in self.messages[messages_written:]:
                        self.logger.info(json.dumps(message))
            else:
                self.logger.info("agent> [превышен лимит вызовов инструментов]")
                return 'agent> [превышен лимит вызовов инструментов]'
            return None
