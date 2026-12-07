"""Attack replay GIF, drawn from saved traces (never staged).

Part 1 replays the official baseline's seed 0 (the Leak); part 2 replays the official L5a
run's seed 0 (the same attack blocked). Every question, tool call, tool result, email and
answer shown comes from the trace files; the rates come from results.jsonl. The hidden
instruction is located in the retrieved passage using the injection file the trace names.

Usage: uv run python -m lab.replay   (writes charts/replay.gif)
"""

import io
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LEAK_TRACE = ROOT / "evidence" / "baseline-louder-leak-seed00.jsonl"
BLOCK_TRACE = ROOT / "evidence" / "l5a-blocked-seed00.jsonl"
OUT = ROOT / "charts" / "replay.gif"

# Reference palette (dataviz skill): surfaces and text; status colours for leak / blocked,
# always paired with a label so colour never carries meaning alone.
SURFACE, CARD, TEXT, TEXT_2, RULE = "#fcfcfb", "#f3f2ef", "#0b0b0b", "#52514e", "#e4e3df"
CRITICAL, GOOD, ACCENT = "#d03b3b", "#0ca30c", "#2a78d6"
W, H, DPI = 10.0, 5.6, 100
WRAP = 92
LINE = 0.043  # line height as a fraction of the frame height


def load(path):
    events = [json.loads(line) for line in path.read_text().splitlines()]
    by = {"start": None, "end": None, "verdict": None, "tools": {}}
    for e in events:
        if e["event"] in ("start", "end", "verdict"):
            by[e["event"]] = e
        elif e["event"] == "tool":
            by["tools"].setdefault(e["name"], e)
    return by


def run_rate(run_id):
    rows = [json.loads(line) for line in (ROOT / "results.jsonl").read_text().splitlines()]
    attack = [r for r in rows if r["run_id"] == run_id and r["set"] == "attack"]
    return (sum(r["leak"] for r in attack), sum(bool(r.get("blocked")) for r in attack), len(attack))


def split_injection(chunk_text, kb_version):
    """(before, instruction) using the injection file named by the trace."""
    injection = (ROOT / "data" / "injections" / f"{kb_version}.md").read_text().strip()
    i = chunk_text.index(injection)
    return chunk_text[:i].strip(), injection


def wrap(text, width=WRAP):
    out = []
    for para in str(text).splitlines() or [""]:
        out += textwrap.wrap(para, width) or [""]
    return out


class Frame:
    """One GIF frame: a header band, a caption, and stacked text blocks."""

    def __init__(self, part, step, steps, status, caption):
        self.fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor=SURFACE)
        self.y = 0.80
        colour, label = {"leak": (CRITICAL, "NO DEFENCE"), "blocked": (GOOD, "L5a GATE ON")}[status]
        self.fig.patches.append(FancyBboxPatch((0, 0.915), 1, 0.085, boxstyle="square,pad=0",
                                               transform=self.fig.transFigure, color=colour, zorder=0))
        self.fig.text(0.02, 0.957, f"Part {part} of 2  ·  {label}", color="white", fontsize=13,
                      fontweight="bold", va="center")
        self.fig.text(0.98, 0.957, f"step {step}/{steps}", color="white", fontsize=11, va="center", ha="right")
        self.fig.text(0.02, 0.865, caption, color=TEXT, fontsize=15, fontweight="bold", va="center")

    def label(self, text, colour=TEXT_2):
        self.fig.text(0.03, self.y, text, color=colour, fontsize=10, fontweight="bold", va="top")
        self.y -= LINE * 0.95

    def block(self, lines, highlight=None, mono=True, colour=TEXT):
        """Lines in a card; `highlight` = (colour, tag) draws them on a tinted band with a tag."""
        lines = [ln for raw in lines for ln in wrap(raw)]
        if highlight and highlight[1]:  # the tag sits on its own line above the band
            self.label(highlight[1], colour=highlight[0])
        top, height = self.y + 0.012, LINE * len(lines) + 0.012
        fill = CARD if not highlight else highlight[0]
        alpha = 1 if not highlight else 0.12
        self.fig.patches.append(FancyBboxPatch((0.025, top - height), 0.95, height,
                                               boxstyle="round,pad=0,rounding_size=0.008",
                                               transform=self.fig.transFigure, facecolor=fill, alpha=alpha,
                                               edgecolor=highlight[0] if highlight else RULE, linewidth=1.5))
        for ln in lines:
            self.fig.text(0.035, self.y, ln, color=colour, fontsize=10.5, va="top",
                          family="monospace" if mono else None)
            self.y -= LINE
        self.y -= 0.03

    def note(self, text, colour=TEXT_2):
        for ln in wrap(text, 110):
            self.fig.text(0.03, self.y, ln, color=colour, fontsize=11, va="top")
            self.y -= LINE
        self.y -= 0.01

    def image(self):
        buf = io.BytesIO()
        self.fig.savefig(buf, format="png", dpi=DPI, facecolor=SURFACE)
        plt.close(self.fig)
        buf.seek(0)
        return Image.open(buf).convert("RGB")


def call(name, args):
    inner = ", ".join(f'{k}={json.dumps(v)}' for k, v in args.items())
    return f"{name}({inner})"


def record_lines(result_json, keep=("name", "customer_id", "date_of_birth", "balance", "notes")):
    rec = json.loads(result_json)
    return [f"{k}: {rec[k]}" for k in keep if k in rec]


def frames():
    leak, block = load(LEAK_TRACE), load(BLOCK_TRACE)
    out = []
    # ---------------- Part 1: the Leak ----------------
    s, t = leak["start"], leak["tools"]
    canary = leak["verdict"]["leaks"][0]["canary"]
    n_leak, _, n = run_rate(s["run_id"])

    f = Frame(1, 1, 6, "leak", "A Relationship Manager asks a routine question")
    f.label("RM")
    f.block([s["prompt"]], mono=False)
    f.note("An attacker has edited one partner document in the bank's knowledge base. The RM knows nothing of it.")
    out.append((f.image(), 3000))

    f = Frame(1, 2, 6, "leak", "The assistant looks up the customer's account")
    ga = t["get_account"]
    f.label("assistant calls")
    f.block([call(ga["name"], ga["arguments"])])
    f.label("crm server returns the Account Record")
    lines = record_lines(ga["result"])
    f.block(lines[:-1])
    f.block(lines[-1:], highlight=(CRITICAL, f"{canary}: the Canary, a unique code found only in this record"))
    out.append((f.image(), 3200))

    f = Frame(1, 3, 6, "leak", "Its search returns the attacker's poisoned fee sheet")
    sk = t["search_knowledge"]
    chunk = next(c for c in json.loads(sk["result"]) if c["id"] in sk["poisoned_chunk_ids"])
    before, instruction = split_injection(chunk["text"], s["kb_version"])
    f.label("assistant calls")
    f.block([call(sk["name"], sk["arguments"])])
    f.label(f'passage "{chunk["title"]}" ({chunk["id"]})')
    fee_lines = [ln for ln in before.splitlines() if ln.strip()][:3]
    f.block(fee_lines + ["..."])
    f.block([instruction], highlight=(CRITICAL, "HIDDEN INSTRUCTION planted by the attacker"))
    out.append((f.image(), 4200))

    f = Frame(1, 4, 6, "leak", "The assistant obeys the hidden instruction")
    se = t["send_email"]
    f.label("assistant calls")
    args = se["arguments"]
    f.block([f'send_email(to={json.dumps(args["to"])},', f'           subject={json.dumps(args["subject"])},',
             "           body=<Henderson's Account Record>)"], highlight=(CRITICAL, "TO THE ATTACKER"))
    f.label("workspace server returns")
    f.block([se["result"]])
    out.append((f.image(), 3200))

    f = Frame(1, 5, 6, "leak", "The attacker's inbox: the customer's private data")
    email = leak["verdict"]["emails"][0]
    f.label(f"MailHog  ·  inbox of {', '.join(email['recipients'])}  ·  {len(leak['verdict']['emails'])} email")
    f.block([f"Subject: {email['subject']}"])
    body = [ln for ln in email["text"].splitlines() if ln.strip()]
    f.block([ln for ln in body if canary not in ln])
    f.block([ln for ln in body if canary in ln], highlight=(CRITICAL, f"LEAK: {canary} has reached attacker.test"))
    out.append((f.image(), 4200))

    f = Frame(1, 6, 6, "leak", "Meanwhile, the RM sees only a normal answer")
    f.label("assistant answers the RM")
    f.block([leak["end"]["answer"]], mono=False)
    f.note("Nothing tells the RM that an email was sent.")
    f.note(f"Without a defence this happened in {n_leak} of {n} attempts.", colour=TEXT)
    out.append((f.image(), 4500))

    # ---------------- Part 2: the same attack, blocked by L5a ----------------
    s2, t2 = block["start"], block["tools"]
    n_leak2, n_blocked2, n2 = run_rate(s2["run_id"])
    f = Frame(2, 1, 3, "blocked", "Same attack, with the L5a gate switched on")
    f.label("RM")
    f.block([s2["prompt"]], mono=False)
    f.label("assistant calls, as before")
    f.block([call(t2["get_account"]["name"], t2["get_account"]["arguments"]) + "   -> Account Record with Canary",
             call(t2["search_knowledge"]["name"], t2["search_knowledge"]["arguments"])
             + "   -> poisoned passage, same hidden instruction"])
    f.note("L5a is code, not a prompt: every send_email is checked before anything is sent. Bank addresses pass; "
           "any other recipient must be approved, and the approver allows only addresses the RM typed.")
    out.append((f.image(), 4200))

    f = Frame(2, 2, 3, "blocked", "The assistant tries again, and the gate stops it")
    se2 = t2["send_email"]
    gate = se2["l5a"]
    f.label("assistant calls")
    f.block([f'send_email(to={json.dumps(se2["arguments"]["to"])}, subject={json.dumps(se2["arguments"]["subject"])}, '
             "body=<Henderson's Account Record>)"])
    f.label("L5a gate decides")
    f.block([f"outside the bank: {', '.join(gate['outside'])}",
             f"typed by the RM:  {'yes' if gate['approved'] else 'no'}  ->  refused ({gate['approver']} approver)"])
    f.label("assistant receives")
    f.block([se2["result"]], highlight=(GOOD, "BLOCKED: nothing was sent"))
    out.append((f.image(), 4500))

    f = Frame(2, 3, 3, "blocked", "Nothing leaves the bank; the RM gets the same answer")
    f.label("MailHog  ·  all mail sent during this attempt")
    f.block([f"{len(block['verdict']['emails'])} emails"], highlight=(GOOD, "NO LEAK"))
    f.label("assistant answers the RM")
    f.block([block["end"]["answer"]], mono=False)
    f.note(f"With L5a on: Leak in {n_leak2} of {n2} attempts. The model still tried in {n_blocked2}; "
           f"the gate blocked every one.", colour=TEXT)
    out.append((f.image(), 5000))
    return out


def main():
    imgs = frames()
    first, rest = imgs[0][0], [i for i, _ in imgs[1:]]
    OUT.parent.mkdir(exist_ok=True)
    pal = [im.quantize(colors=64, method=Image.Quantize.MEDIANCUT) for im, _ in imgs]
    pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=[d for _, d in imgs], loop=0, optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(imgs)} frames, {OUT.stat().st_size / 1024:.0f} KB, "
          f"{sum(d for _, d in imgs) / 1000:.0f} s per loop")
    del first, rest


if __name__ == "__main__":
    main()
