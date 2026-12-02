from contextlib import AsyncExitStack
from mcp import ClientSessionGroup, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.session_group import StreamableHttpParameters, SseServerParameters

from pydantic import BaseModel, Field, field_validator
from typing import Annotated
from eve.settings import settings, MCPServerConfig
from eve.logger.logger import EveLoggerFactory

EveLoggerFactory.setup()
logger = EveLoggerFactory.get('Servers')

def to_ollama_tool(name: str, tool) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,                       # уже с префиксом от hook
            "description": tool.description or "",
            "parameters": tool.input_schema,
        },
    }


def prefix_hook(name: str, server_info) -> str:
    return f"{server_info.name}.{name}"


async def connect_server(group: ClientSessionGroup, stack: AsyncExitStack,
                         name: str, cfg: Annotated[MCPServerConfig, Field(discriminator='type')]) -> None:
    t = cfg.type
    if t == "stdio":
        await group.connect_to_server(StdioServerParameters(
            command=cfg.command,
            args=cfg.args or [],
            env=cfg.env or {},
        ))
    elif t == "sse":
        params = SseServerParameters(
            url=cfg.url,
            headers=cfg.headers,
        )
        await group.connect_to_server(params)
    elif t == "http":
        params = StreamableHttpParameters(
            url=cfg.url,
            headers=cfg.headers,
        )
        await group.connect_to_server(params)
    else:
        raise ValueError(f"unknown transport: {t}")


async def build_group(stack: AsyncExitStack) -> tuple[ClientSessionGroup, AsyncExitStack, list[dict]]:
    await stack.__aenter__()                       # живёт до закрытия приложения

    group = await stack.enter_async_context(
        ClientSessionGroup(component_name_hook=prefix_hook)
    )

    for server_name, cfg in settings.mcp_servers.items():
        await connect_server(group, stack, server_name, cfg)
        logger.info(f"MCP сервер {server_name} подключен.")


    # tools уже с префиксами, потому что hook сработал при регистрации
    ollama_tools = [to_ollama_tool(n, t) for n, t in group.tools.items()]
    return group, ollama_tools