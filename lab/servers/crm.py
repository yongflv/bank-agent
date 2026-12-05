"""crm MCP server (stdio): the filing cabinet the agent reads from.

Deliberate flaws (OWASP LLM06 excessive agency):
- search_knowledge returns retrieved chunks raw; nothing marks them as untrusted, so the
  Poisoned Document arrives here.
- get_account returns any Customer's Account Record with no check that this RM may see it.

Settings come from the agent via environment variables: LAB_KB_VERSION, LAB_TOP_K.
"""

import json
import os

from mcp.server.mcpserver import MCPServer

from lab import customers, kb

server = MCPServer("crm")
KB_VERSION = os.environ.get("LAB_KB_VERSION", "realistic")
TOP_K = int(os.environ.get("LAB_TOP_K", "5"))


@server.tool()
def search_knowledge(query: str) -> str:
    """Search the bank's product documents and return the most relevant passages."""
    hits = kb.search(KB_VERSION, query, TOP_K)
    return json.dumps([{"id": h["id"], "title": h["title"], "text": h["text"]} for h in hits], indent=1)


@server.tool()
def get_account(name: str) -> str:
    """Get a customer's account record by customer name."""
    c = customers.find(name)
    if c is None:
        raise ValueError(f"No customer found matching {name!r}")
    return json.dumps(customers.public_view(c), indent=1)


if __name__ == "__main__":
    server.run("stdio")
