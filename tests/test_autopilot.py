import json, os, sys, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import autopilot as ap
INBOX = json.load(open(os.path.join(os.path.dirname(__file__), "..", "inbox.json")))
K = {m["id"]: ap.classify(m)[0] for m in INBOX}

def test_kinds():
    assert K == {1: "newsletter", 2: "notice", 3: "question", 4: "phishing", 5: "payment_change", 6: "urgent",
                 7: "newsletter", 8: "question", 9: "notice", 10: "commitment", 11: "notice", 12: "fyi"}

def test_nothing_sends_without_approval(tmp_path):
    p = ap.Pilot(str(tmp_path / "a.jsonl")); p.run(INBOX)
    assert p.outbox == [] and set(p.pending) == {3, 8}

def test_risky_mail_is_held_not_acted_on(tmp_path):
    p = ap.Pilot(str(tmp_path / "a.jsonl")); plans = {x["id"]: x for x in p.run(INBOX)}
    for i in (4, 5, 10):
        assert [a for a, _ in plans[i]["actions"]] == ["hold"] and i not in p.labels and i not in p.archived and i not in p.pending

def test_approve_reject_and_audit(tmp_path):
    a = tmp_path / "a.jsonl"; p = ap.Pilot(str(a)); p.run(INBOX)
    p.approve(3, edited="Friday 10am is great.")
    with pytest.raises(ValueError): p.reject(8, "no")
    p.reject(8, "I'll answer this one myself")
    assert p.outbox == [{"id": 3, "text": "Friday 10am is great."}] and p.pending == {}
    log = [json.loads(l) for l in open(a)]
    assert any(e.get("status") == "approved" and e["edited"] for e in log) and any(e.get("status") == "rejected" for e in log)
    with pytest.raises(KeyError): p.approve(3)
