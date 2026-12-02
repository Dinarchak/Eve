from pydantic import BaseModel
from enum import Enum
import os
from ollama import chat
from eve.servers_manager import build_group
from contextlib import AsyncExitStack
from eve.logger import EveLoggerFactory
from eve.settings import settings
import asyncio
import json


class Roles(Enum):
    SYS = 'system'
    USER = 'user'
    ASS = 'assistant'
    TOOL = 'tool'

class Message(BaseModel):
    role: Roles
    content: str

EveLoggerFactory.setup(
    level='info',
    output='file',
    file=f'messages_history_{len(os.listdir(settings.logs_base_path)) + 1}.jsonl',
    json_format=True,
    fmt="[{level}] {time} | {message}"
)

logger = EveLoggerFactory.get('Messages')
messages_written = 0  # число сообщений, что уже залогировано

async def main():

    async with AsyncExitStack() as stack:
        group, tools = await build_group(stack)

        messages = []
        while True:
            user_text = input("you> ").strip()
            if user_text in ("/quit", "/exit"):
                break

            messages.append({"role": "user", "content": user_text})
            logger.info(json.dumps(messages[-1]))
            messages_written = len(messages_written)

            for _ in range(8):                      # лимит внутреннего цикла
                resp = chat(model="qwen2.5:7b", messages=messages, tools=tools)
                messages.append(resp.message.model_dump())

                if not resp.message.tool_calls:
                    print(f"agent> {resp.message.content}")
                    break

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

                    messages.append({
                        "role": "tool",
                        "tool_name": call.function.name,
                        "content": content,
                    })

                    for message in messages[messages_written:]:
                        logger.info(json.dumps(message))
            else:
                logger.info("agent> [превышен лимит вызовов инструментов]")


if __name__ == '__main__':
    asyncio.run(main())
