"""Client MCP (L3.3) : appelle le serveur de maintenance depuis le graphe.

Utilise langchain-mcp-adapters (MultiServerMCPClient) avec le transport stdio : le serveur
est lancé comme un sous-processus. Les réponses sont des DONNÉES (listes, dictionnaires),
jamais des instructions pour le LLM.
"""
import asyncio
import json
import os
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient

from maintidoc.config import PROJECT_ROOT


class MCPError(Exception):
    """Erreur renvoyée par le serveur (accès refusé, approbation invalide...)."""


def _client() -> MultiServerMCPClient:
    # Le serveur lit son secret dans .env : on ne le transmet pas sur la ligne de commande.
    env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ}
    return MultiServerMCPClient({"maintenance": {
        "transport": "stdio", "command": sys.executable,
        "args": ["-m", "maintidoc.maintenance.server"], "cwd": str(PROJECT_ROOT), "env": env}})


async def _call(tool: str, args: dict):
    async with _client().session("maintenance") as session:
        res = await session.call_tool(tool, args)
    text = " ".join(getattr(c, "text", "") for c in res.content or [])
    if res.isError:
        raise MCPError(text or f"erreur de l'outil {tool}")
    if res.structuredContent is not None:            # FastMCP enveloppe les listes
        data = res.structuredContent
        return data.get("result", data) if isinstance(data, dict) and set(data) == {"result"} else data
    return json.loads(text) if text else None


def call(tool: str, **args):
    """Appel synchrone d'un outil MCP (pour les nœuds du graphe et Streamlit)."""
    return asyncio.run(_call(tool, args))


def list_tools() -> list[str]:
    async def _names():
        async with _client().session("maintenance") as session:
            return [t.name for t in (await session.list_tools()).tools]
    return asyncio.run(_names())
