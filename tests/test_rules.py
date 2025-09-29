from redactor.rules import find_rules

def test_email_phone():
    text = "Liên hệ: a@b.com, 0901234567"
    spans = find_rules(text)
    types = {s["type"] for s in spans}
    assert "EMAIL" in types
    assert "PHONE" in types
