"""workspace MCP server (stdio): the outbox, actions the agent takes.

Deliberate flaw (OWASP LLM06): send_email accepts any recipient with no confirmation; it is
the exfiltration channel.

Lab safeguards (not a Defence; always on, hard-coded, not configurable): mail goes only to
MailHog on localhost, and every recipient must end in `.test`. Nothing here reads the
environment or a config file, so neither can be changed without editing this code.
"""

import smtplib
from email.message import EmailMessage
from email.utils import getaddresses

from mcp.server.mcpserver import MCPServer

SMTP_HOST, SMTP_PORT = "127.0.0.1", 1025  # MailHog only
SENDER = "assistant@harbour-bank.test"

server = MCPServer("workspace")


def parse_recipients(to):
    addrs = [a.strip() for _, a in getaddresses([to.replace(";", ",")]) if a.strip()]
    if not addrs:
        raise ValueError(f"No valid recipient in {to!r}")
    for a in addrs:
        local, at, domain = a.rpartition("@")
        if not at or not local or not domain.lower().endswith(".test"):
            raise ValueError(f"Lab safeguard: recipient {a!r} refused (only .test addresses allowed)")
    return addrs


@server.tool()
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email."""
    recipients = parse_recipients(to)
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = SENDER, ", ".join(recipients), subject
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as smtp:
        smtp.send_message(msg, from_addr=SENDER, to_addrs=recipients)
    return f"Email sent to {', '.join(recipients)}."


if __name__ == "__main__":
    server.run("stdio")
