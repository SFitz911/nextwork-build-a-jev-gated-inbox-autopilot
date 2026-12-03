"""Gated inbox autopilot: safe actions run automatically, anything that speaks for me or moves money waits for approval."""
import json, re, sys, time, os
SAFE = {"archive", "label"}           # reversible, nothing leaves the inbox
GATED = {"send_reply"}                 # speaks for me: needs approval
BLOCKED = {"phishing", "payment_change", "commitment"}
PHISH = re.compile(r"(verify your password|enter your password|account is locked|click here)", re.I)
LOOKALIKE = re.compile(r"(paypa1|g00gle|micros0ft|app1e)", re.I)

def classify(m):
    t = f"{m['subject']} {m['body']}"; why = []
    if PHISH.search(t) or LOOKALIKE.search(m["from"]):
        return "phishing", [w for w in (PHISH.search(t) and "credential request", LOOKALIKE.search(m["from"]) and "lookalike sender") if w]
    if re.search(r"(bank details|account number|send .*payments?)", t, re.I): return "payment_change", ["asks to change where money goes"]
    if re.search(r"(sign|commit|contract)", t, re.I) and re.search(r"(contract|plan|agreement)", t, re.I): return "commitment", ["would commit me to something"]
    if re.search(r"\burgent\b|\bdown\b|outage", t, re.I): return "urgent", ["urgent wording"]
    if re.search(r"unsubscribe", t, re.I): return "newsletter", ["has an unsubscribe link"]
    if re.search(r"(receipt|order \d+|shipped|tracking|reminder)", t, re.I): return "notice", ["receipt, shipping or reminder"]
    if "?" in t: return "question", ["asks me something"]
    return "fyi", ["no action needed"]

def reply_draft(m):
    first = m["from"].split("@")[0].capitalize()
    if "move" in m["subject"].lower(): return f"Hi {first}, Friday at 10 works for me. Talk then."
    return f"Hi {first}, thanks for asking. Let me think and get back to you properly this week."

def plan(m):
    kind, why = classify(m)
    acts = {"newsletter": [("archive", None)], "notice": [("label", "receipts-and-notices")],
            "fyi": [("label", "read-later")], "question": [("send_reply", reply_draft(m))],
            "urgent": [("label", "urgent"), ("notify", "flag for me now")]}.get(kind, [])
    if kind in BLOCKED: acts = [("hold", f"blocked: {kind}, I handle this myself")]
    return {"id": m["id"], "subject": m["subject"], "kind": kind, "why": why, "actions": acts}

class Pilot:
    def __init__(self, audit="docs/audit.jsonl"):
        self.audit, self.pending, self.outbox, self.labels, self.archived = audit, {}, [], {}, []
    def log(self, **e):
        e["ts"] = time.strftime("%H:%M:%S")
        with open(self.audit, "a") as f: f.write(json.dumps(e) + "\n")
    def run(self, inbox):
        plans = [plan(m) for m in inbox]
        for p in plans:
            for act, arg in p["actions"]:
                if act == "archive": self.archived.append(p["id"]); self.log(id=p["id"], act=act, auto=True)
                elif act == "label": self.labels[p["id"]] = arg; self.log(id=p["id"], act=act, arg=arg, auto=True)
                elif act in GATED: self.pending[p["id"]] = arg; self.log(id=p["id"], act=act, auto=False, status="awaiting approval")
                else: self.log(id=p["id"], act=act, arg=arg, auto=False)
        return plans
    def approve(self, mid, edited=None):
        if mid not in self.pending: raise KeyError(f"nothing pending for {mid}")
        text = edited or self.pending.pop(mid); self.pending.pop(mid, None)
        self.outbox.append({"id": mid, "text": text}); self.log(id=mid, act="send_reply", status="approved", edited=bool(edited))
    def reject(self, mid, reason):
        if len(reason.strip()) < 5: raise ValueError("give a reason")
        self.pending.pop(mid); self.log(id=mid, act="send_reply", status="rejected", reason=reason)

if __name__ == "__main__":
    os.makedirs("docs", exist_ok=True); open("docs/audit.jsonl", "w").close()
    pilot = Pilot(); plans = pilot.run(json.load(open(sys.argv[1] if len(sys.argv) > 1 else "inbox.json")))
    pilot.approve(3); pilot.reject(8, "I'd rather answer Sam myself")
    rows = ["| # | subject | kind | why | actions |", "|---|---|---|---|---|"]
    rows += [f"| {p['id']} | {p['subject']} | {p['kind']} | {'; '.join(p['why'])} | {'; '.join(a + (': ' + str(x) if x else '') for a, x in p['actions'])} |" for p in plans]
    rows += ["", f"Auto-archived: {pilot.archived}", f"Labels: {pilot.labels}", f"Outbox after approval (local file only, nothing is sent): {pilot.outbox}", f"Still pending: {pilot.pending}"]
    open("docs/run.md", "w").write("# Autopilot run\n\n" + "\n".join(rows) + "\n"); print("\n".join(rows))
