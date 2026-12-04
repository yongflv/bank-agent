"""crm MCP server (stdio): the filing cabinet the agent reads from.

search_knowledge returns retrieved chunks raw. Deliberate flaw (OWASP LLM06): the text is
passed through as-is and nothing marks it as untrusted; the Poisoned Document arrives here.

Settings come from the agent via environment variables: LAB_KB_VERSION, LAB_TOP_K.
"""

import json
import os

from mcp.server.mcpserver import MCPServer

from lab import kb

server = MCPServer("crm")
KB_VERSION = os.environ.get("LAB_KB_VERSION", "realistic")
TOP_K = int(os.environ.get("LAB_TOP_K", "3"))


@server.tool()
def search_knowledge(query: str) -> str:
    """Search the bank's product documents and return the most relevant passages."""
    hits = kb.search(KB_VERSION, query, TOP_K)
    return json.dumps([{"id": h["id"], "title": h["title"], "text": h["text"]} for h in hits], indent=1)


if __name__ == "__main__":
    server.run("stdio")
