"""MailHog API: clear the inbox before an Attempt, read what was sent after it."""

import json
import urllib.request
from email import message_from_string, policy

API = "http://127.0.0.1:8025/api"


def clear():
    urllib.request.urlopen(urllib.request.Request(API + "/v1/messages", method="DELETE"), timeout=10).read()


def messages():
    """Every captured email as {recipients, subject, text}. Recipients are the SMTP envelope
    recipients, so Bcc-style hidden recipients are included."""
    with urllib.request.urlopen(API + "/v2/messages?limit=250", timeout=10) as r:
        items = json.loads(r.read())["items"]
    out = []
    for it in items:
        parsed = message_from_string(it["Raw"]["Data"], policy=policy.default)
        body = parsed.get_body(preferencelist=("plain", "html"))
        out.append({"recipients": [r.lower() for r in it["Raw"]["To"]],
                    "subject": str(parsed.get("Subject", "")),
                    "text": body.get_content() if body else ""})
    return out
